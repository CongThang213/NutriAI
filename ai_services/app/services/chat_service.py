"""
Chat Service - RAG Pipeline
Retrieval-Augmented Generation for nutrition Q&A
"""

import asyncio
import google.generativeai as genai
from typing import Dict, Optional, List
import logging
import time
import re
import inspect

from app.services.retrieval_service import RetrievalService
from app.prompts.chatbot_prompt import build_chatbot_prompt
from app.services.function_calling_tools import (
    FunctionCallingTools,
    WRITE_TOOL_NAMES,
    get_active_tools,
)

from app.config import settings

logger = logging.getLogger(__name__)


class ChatService:
    """Service for answering nutrition questions using RAG"""

    GEMINI_CHAT_TIMEOUT_SECONDS = 20.0

    async def _call_generate_content(self, model, *args, **kwargs):
        """Run sync Gemini generate_content off the event loop with a hard 20s timeout."""
        return await asyncio.wait_for(
            asyncio.to_thread(
                model.generate_content,
                *args,
                request_options={"timeout": self.GEMINI_CHAT_TIMEOUT_SECONDS},
                **kwargs,
            ),
            timeout=self.GEMINI_CHAT_TIMEOUT_SECONDS,
        )
    
    @staticmethod
    def preprocess_query(query: str) -> str:
        """
        Extract key terms from Vietnamese question for better semantic search
        
        Removes question words and patterns to improve search relevance.
        
        Examples:
            "Thịt bò có bao nhiêu calories?" → "Thịt bò calories"
            "Cam có chứa vitamin C không?" → "Cam vitamin C"
            "Cơm trắng carbs bao nhiêu?" → "Cơm trắng carbs"
        
        Args:
            query: Original Vietnamese question
        
        Returns:
            Processed query with key terms only
        """
        processed = query
        
        # "có chứa X không" → "X"
        processed = re.sub(r'có\s+chứa\s+([\w\s]+?)\s+không', r'\1', processed)
        
        # Remove common question words
        patterns = [
            r'\bcó bao nhiêu\b', r'\bbao nhiêu\b', r'\bchứa\b',
            r'\bcó\b', r'\bkhông\b', r'\bgiá trị\b', r'\blượng\b', r'\bhàm lượng\b'
        ]
        for pattern in patterns:
            processed = re.sub(pattern, '', processed)
        
        # Remove punctuation and clean whitespace
        processed = re.sub(r'[?!,.]', '', processed)
        processed = ' '.join(processed.split())
        
        return processed.strip()

    @staticmethod
    def _is_direct_nutrition_question(question: str) -> bool:
        lowered = (question or "").lower()
        nutrition_keywords = [
            "calo", "kcal", "calorie", "calories",
            "protein", "đạm", "dam",
            "carb", "carbs", "tinh bột", "tinh bot",
            "fat", "chất béo", "chat beo", "béo",
            "bao nhiêu", "bao nhieu", "macros"
        ]
        return any(keyword in lowered for keyword in nutrition_keywords)

    @staticmethod
    def _build_function_calling_prompt(
        query: str,
        user_context: Optional[Dict],
        has_auth_token: bool,
    ) -> str:
        context_parts = []
        if user_context:
            goal = user_context.get("goal_type")
            daily_target = user_context.get("daily_target")
            consumed_today = user_context.get("consumed_today")
            health_status = user_context.get("health_status")
            recovery_mode = user_context.get("recovery_mode")
            if goal:
                context_parts.append(f"goal={goal}")
            if daily_target is not None:
                context_parts.append(f"daily_target={daily_target}")
            if consumed_today is not None:
                context_parts.append(f"consumed_today={consumed_today}")
            if health_status:
                context_parts.append(f"health_status={health_status}")
            if recovery_mode is not None:
                context_parts.append(f"recovery_mode={recovery_mode}")

            water_tracking = user_context.get("water_tracking") or {}
            if water_tracking:
                total_water = water_tracking.get("total_water_ml")
                daily_target_ml = water_tracking.get("daily_target_ml")
                if total_water is not None and daily_target_ml is not None:
                    context_parts.append(f"water={total_water}/{daily_target_ml}ml")

        auth_hint = "authenticated" if has_auth_token else "anonymous"
        context_line = ", ".join(context_parts) if context_parts else "none"

        if settings.ENABLE_AI_WRITE_TOOLS:
            tool_instruction = (
                "If user asks to log food, log water, update health status, ask for recovery meals, "
                "update goals, meal plans, or progress, call the matching tool first."
            )
        else:
            tool_instruction = (
                "Write tools are currently disabled. You may only call read-only lookup/analysis tools. "
                "NEVER claim that you have logged food, logged water, changed health status, updated goals, "
                "or modified meal plans. If the user asks to record or change data, politely guide them to "
                "perform that action directly in the NutriAI web app UI."
            )

        return (
            "You are NutriAI assistant. Use tools when actions or data retrieval are needed. "
            f"{tool_instruction}\n"
            f"User auth state: {auth_hint}.\n"
            f"User context: {context_line}.\n"
            "When health_status indicates sickness or recovery_mode is true, prefer gentle recovery-first guidance and use health/water tools instead of pushing aggressive nutrition goals.\n"
            f"User query: {query}"
        )
    
    def __init__(self, api_key: str, retrieval_service: RetrievalService):
        """
        Initialize chat service
        
        Args:
            api_key: Google AI API key
            retrieval_service: RetrievalService for document retrieval
        """
        genai.configure(api_key=api_key)
        model_name = settings.GEMINI_MODEL
        self.model = genai.GenerativeModel(model_name)
        self.model_with_tools = genai.GenerativeModel(
            model_name,
            tools=[get_active_tools()]
        )
        self.retrieval = retrieval_service
        self.function_tools = FunctionCallingTools(retrieval_service)
        
        logger.info(f"✅ ChatService initialized with Gemini ({model_name}) + 9 Function Calling tools (⭐ Updated - Task 11)")
    
    def _synthesize_rag_fallback(
        self,
        question: str,
        docs: List[Dict],
        user_context: Optional[Dict] = None,
    ) -> str:
        """Synthesize a high-quality response from retrieved RAG documents when LLM API quota is exceeded."""
        if docs:
            top_doc = docs[0]
            content = top_doc.get("content", "").strip()
            title = top_doc.get("title", "")

            parts = [f"Dựa trên cơ sở dữ liệu dinh dưỡng NutriAI ({title}):\n"]
            # Extract first 2-3 substantive paragraphs
            paragraphs = [p.strip() for p in content.split("\n\n") if p.strip() and not p.strip().startswith("#")]
            if paragraphs:
                parts.append("\n\n".join(paragraphs[:3]))
            else:
                parts.append(content[:600])

            if len(docs) > 1:
                other_titles = [d.get("title") for d in docs[1:3] if d.get("title")]
                if other_titles:
                    parts.append(f"\n\n📌 Thông tin liên quan: {', '.join(other_titles)}")

            if user_context and user_context.get("goal_type"):
                goal = user_context.get("goal_type")
                if goal == "weight_loss":
                    parts.append("\n\n💡 Mẹo từ chuyên gia NutriAI: Hãy chú ý duy trì thâm hụt calo hợp lý, ưu tiên đạm nạc và chất xơ để no lâu.")
                elif goal == "weight_gain":
                    parts.append("\n\n💡 Mẹo từ chuyên gia NutriAI: Bổ sung thêm các loại hạt hoặc dầu ô liu để tăng năng lượng lành mạnh.")

            return "\n".join(parts)

        # Contextual general nutrition advice
        q_lower = question.lower()
        if any(w in q_lower for w in ["giảm cân", "giam can", "calorie deficit", "thâm hụt"]):
            return (
                "Để giảm cân bền vững và khoa học, bạn nên áp dụng nguyên tắc thâm hụt calo (Calorie Deficit) "
                "khoảng 300 - 500 kcal/ngày so với TDEE. Đồng thời, duy trì lượng đạm (protein) từ 1.6 - 2.0g/kg cân nặng "
                "để giữ cơ bắp, kết hợp uống đủ 2 - 2.5 lít nước mỗi ngày và ưu tiên thực phẩm nguyên phần (whole foods)."
            )
        elif any(w in q_lower for w in ["tăng cân", "tang can", "tăng cơ", "tang co"]):
            return (
                "Để tăng cân và xây dựng cơ bắp hiệu quả, bạn nên tạo mức thặng dư calo nhẹ từ 300 - 500 kcal/ngày, "
                "nạp đủ 1.8 - 2.2g protein/kg thể trọng qua các bữa ăn giàu đạm như ức gà, cá, trứng, sữa và tập kháng lực đều đặn."
            )
        elif any(w in q_lower for w in ["nước", "nuoc", "uống nước", "uong nuoc"]):
            return (
                "Khuyến nghị lượng nước hàng ngày là khoảng 0.04L trên mỗi kg cân nặng (trung bình 2 - 2.5 lít/ngày). "
                "Uống một ly nước trước bữa ăn 30 phút cũng giúp tăng cường trao đổi chất và kiểm soát cơn thèm ăn tốt hơn."
            )
        else:
            return (
                "NutriAI khuyến nghị bạn xây dựng chế độ ăn cân bằng 3 nhóm chất đa lượng: "
                "Chất đạm (20-30%), Tinh bột phức hợp (45-55%), và Chất béo lành mạnh (20-30%). "
                "Bạn có thể tra cứu chi tiết giá trị dinh dưỡng cụ thể từng món trong mục 'Thực phẩm' hoặc 'Công thức' của ứng dụng."
            )

    async def answer_question(
        self,
        question: str,
        user_context: Optional[Dict] = None,
        top_k: int = 3,
        score_threshold: float = 0.35,
        conversation_context: Optional[str] = None
    ) -> Dict:
        """
        Answer nutrition question using RAG pipeline (⭐ UPDATED - Task 9!)
        
        Pipeline:
        1. Retrieve relevant documents from knowledge base
        2. Build prompt with context, user info, and conversation history
        3. Generate answer using Gemini
        
        Args:
            question: User's nutrition question
            user_context: Optional user info (weight, goals, etc.)
            top_k: Number of documents to retrieve
            score_threshold: Minimum relevance score for documents
            conversation_context: Optional conversation history (NEW!)
        
        Returns:
            Dict with keys:
                - answer: Generated answer text
                - sources: List of source documents used
                - processing_time_ms: Total processing time
                - retrieved_docs: Number of docs retrieved
        
        Example:
            >>> chat = ChatService(api_key="...", retrieval=...)
            >>> result = await chat.answer_question("Phở bò có bao nhiêu calo?")
            >>> print(result['answer'])
            'Một tô phở bò (500g) có khoảng 450-550 calories...'
        """
        start_time = time.time()
        
        if not question or not question.strip():
            logger.warning("Empty question provided")
            return {
                "answer": "Xin lỗi, tôi cần một câu hỏi cụ thể để trả lời.",
                "sources": [],
                "processing_time_ms": 0,
                "retrieved_docs": 0
            }
        
        logger.info(f"🤖 Processing question: {question[:100]}...")
        if conversation_context:
            logger.debug(f"   With conversation context ({len(conversation_context)} chars)")
        
        docs: List[Dict] = []
        try:
            # Step 1: Preprocess query for better search
            processed_query = self.preprocess_query(question)
            if processed_query != question:
                logger.debug(f"   Processed: {processed_query}")
            
            # Step 2: Retrieve relevant documents
            logger.debug(f"📚 Retrieving top {top_k} documents (threshold: {score_threshold})...")
            docs = self.retrieval.search(
                query=processed_query,
                top_k=top_k,
                score_threshold=score_threshold
            )
            
            logger.info(f"   Retrieved {len(docs)} relevant documents")
            
            # Step 3: Build prompt with context and conversation history
            prompt = build_chatbot_prompt(
                question=question,
                context_docs=docs,
                user_context=user_context,
                conversation_context=conversation_context  # NEW!
            )
            
            logger.debug(f"   Prompt length: {len(prompt)} chars")
            
            # Step 3: Generate answer
            logger.debug("🧠 Generating answer with Gemini...")
            response = await self._call_generate_content(
                self.model,
                prompt,
                generation_config={
                    "temperature": 0.7,
                    "max_output_tokens": 500,
                    "top_p": 0.95,
                    "top_k": 40
                }
            )
            
            answer_text = response.text
            
            # Calculate processing time
            processing_time = int((time.time() - start_time) * 1000)
            
            logger.info(f"✅ Answer generated in {processing_time}ms")
            
            return {
                "answer": answer_text,
                "sources": [
                    {
                        "title": doc["title"],
                        "relevance_score": doc["score"]
                    }
                    for doc in docs
                ],
                "processing_time_ms": processing_time,
                "retrieved_docs": len(docs)
            }
            
        except Exception as e:
            processing_time = int((time.time() - start_time) * 1000)
            logger.error(f"❌ Failed to answer question: {str(e)}")
            
            # Intelligent RAG fallback
            fallback_answer = self._synthesize_rag_fallback(question, docs, user_context)
            sources = [
                {
                    "title": doc["title"],
                    "relevance_score": doc["score"]
                }
                for doc in docs
            ]

            return {
                "answer": fallback_answer,
                "sources": sources,
                "processing_time_ms": processing_time,
                "retrieved_docs": len(docs),
                "error": str(e)
            }
    
    def answer_question_sync(
        self,
        question: str,
        user_context: Optional[Dict] = None,
        top_k: int = 3,
        score_threshold: float = 0.5
    ) -> Dict:
        """
        Synchronous version of answer_question (for non-async contexts)
        
        Args:
            Same as answer_question
        
        Returns:
            Same as answer_question
        """
        start_time = time.time()
        
        if not question or not question.strip():
            logger.warning("Empty question provided")
            return {
                "answer": "Xin lỗi, tôi cần một câu hỏi cụ thể để trả lời.",
                "sources": [],
                "processing_time_ms": 0,
                "retrieved_docs": 0
            }
        
        logger.info(f"🤖 Processing question: {question[:100]}...")
        
        try:
            # Step 1: Retrieve
            docs = self.retrieval.search(
                query=question,
                top_k=top_k,
                score_threshold=score_threshold
            )
            
            logger.info(f"   Retrieved {len(docs)} relevant documents")
            
            # Step 2: Build prompt
            prompt = build_chatbot_prompt(
                question=question,
                context_docs=docs,
                user_context=user_context
            )
            
            # Step 3: Generate
            logger.debug("🧠 Generating answer with Gemini...")
            response = self.model.generate_content(
                prompt,
                generation_config={
                    "temperature": 0.7,
                    "max_output_tokens": 500,
                    "top_p": 0.95,
                    "top_k": 40
                }
            )
            
            answer_text = response.text
            processing_time = int((time.time() - start_time) * 1000)
            
            logger.info(f"✅ Answer generated in {processing_time}ms")
            
            return {
                "answer": answer_text,
                "sources": [
                    {
                        "title": doc["title"],
                        "relevance_score": doc["score"]
                    }
                    for doc in docs
                ],
                "processing_time_ms": processing_time,
                "retrieved_docs": len(docs)
            }
            
        except Exception as e:
            processing_time = int((time.time() - start_time) * 1000)
            logger.error(f"❌ Failed to answer question: {str(e)}")
            
            fallback_answer = self._synthesize_rag_fallback(question, docs, user_context)
            sources = [
                {
                    "title": doc["title"],
                    "relevance_score": doc["score"]
                }
                for doc in docs
            ]

            return {
                "answer": fallback_answer,
                "sources": sources,
                "processing_time_ms": processing_time,
                "retrieved_docs": len(docs),
                "error": str(e)
            }
    
    async def answer_with_functions(
        self,
        query: str,
        user_context: Optional[Dict] = None,
        user_id: Optional[str] = None,
        user_token: Optional[str] = None,
    ) -> Dict:
        """
        Answer question with Function Calling capabilities
        
        Workflow:
        1. Send query to Gemini with all 6 tools available
        2. If Gemini calls a function, execute it
        3. Send results back to Gemini for final answer
        4. Return natural language response
        
        Args:
            query: User's question or command
            user_context: Optional user info (weight, goals, etc.)
            user_id: User ID for backend API calls
            user_token: JWT token for authenticated backend operations
        
        Returns:
            Dict with keys:
                - answer: Generated answer text
                - function_called: Name of function called (if any)
                - function_result: Result from function execution
                - processing_time_ms: Total processing time
        
        Example:
            >>> chat = ChatService(api_key="...", retrieval=...)
            >>> result = await chat.answer_with_functions("Find high protein foods")
            >>> print(result['answer'])
            'Here are some high-protein foods: Rabbit Loin (24.5g)...'
        """
        start_time = time.time()
        
        if not query or not query.strip():
            logger.warning("Empty query provided")
            return {
                "answer": "Xin lỗi, tôi cần một câu hỏi cụ thể để trả lời.",
                "function_called": None,
                "function_result": None,
                "processing_time_ms": 0
            }
        
        logger.info(f"🤖 Function Calling Query: {query[:100]}...")
        
        try:
            planning_prompt = self._build_function_calling_prompt(
                query=query,
                user_context=user_context,
                has_auth_token=bool(user_token),
            )

            # Step 1: Send query to Gemini with tools
            response = await self._call_generate_content(
                self.model_with_tools,
                planning_prompt,
                generation_config={
                    "temperature": 0.7,
                    "max_output_tokens": 1000,
                    "top_p": 0.95,
                    "top_k": 40
                }
            )
            
            # Step 2: Check if function was called
            function_called = None
            function_result = None
            
            for part in response.candidates[0].content.parts:
                if hasattr(part, 'function_call') and part.function_call:
                    fn_call = part.function_call
                    function_called = fn_call.name
                    fn_args = dict(fn_call.args)
                    
                    logger.info(f"   🔧 Function Called: {function_called}()")
                    logger.debug(f"   Arguments: {fn_args}")
                    
                    # Step 3: Execute the function
                    if function_called in WRITE_TOOL_NAMES and not settings.ENABLE_AI_WRITE_TOOLS:
                        logger.warning(f"⛔ Blocked disabled write tool call: {function_called}")
                        function_result = {
                            "success": False,
                            "error": "Write tools are disabled. Please perform this action directly in the app UI.",
                        }
                        break

                    function_map = self.function_tools.get_function_map()
                    
                    if function_called in function_map:
                        func = function_map[function_called]
                        
                        # Add user_id to args if function accepts it
                        sig = inspect.signature(func)
                        if 'user_id' in sig.parameters:
                            fn_args['user_id'] = user_id
                        if 'user_token' in sig.parameters:
                            fn_args['user_token'] = user_token
                        
                        # Call async or sync function
                        if inspect.iscoroutinefunction(func):
                            function_result = await func(**fn_args)
                        else:
                            function_result = func(**fn_args)
                        
                        logger.info(f"   ✅ Function executed: {function_result.get('success', 'N/A')}")
                        
                        # Step 4: Send results back to Gemini for final answer
                        response = await self._call_generate_content(
                            self.model_with_tools,
                            [
                                {"role": "user", "parts": [{"text": planning_prompt}]},
                                {
                                    "role": "model",
                                    "parts": [{"function_call": fn_call}]
                                },
                                {
                                    "role": "user",
                                    "parts": [{
                                        "function_response": {
                                            "name": function_called,
                                            "response": function_result
                                        }
                                    }]
                                }
                            ],
                            generation_config={
                                "temperature": 0.7,
                                "max_output_tokens": 1000
                            }
                        )
                    else:
                        logger.error(f"❌ Unknown function: {function_called}")
                        function_result = {"success": False, "error": f"Unknown function: {function_called}"}
                    
                    break
            
            # Extract final answer - safely handle both text and function_call responses
            answer_text = ""
            try:
                # Check if response has text parts
                if hasattr(response, 'text'):
                    answer_text = response.text
                elif hasattr(response, 'candidates') and response.candidates:
                    # Extract text from parts manually
                    for part in response.candidates[0].content.parts:
                        if hasattr(part, 'text') and part.text:
                            answer_text += part.text
                
                # Fallback if no text found
                if not answer_text:
                    if function_called and function_result and function_result.get('success'):
                        answer_text = "Đã thực hiện xong!"
                    else:
                        answer_text = "Đã nhận được yêu cầu."
            except Exception as e:
                logger.warning(f"⚠️  Failed to extract response text: {str(e)}")
                answer_text = "Đã thực hiện xong!" if function_called else "Đã nhận được yêu cầu."
            
            processing_time = int((time.time() - start_time) * 1000)
            logger.info(f"✅ Answer generated in {processing_time}ms")
            
            return {
                "answer": answer_text,
                "function_called": function_called,
                "function_result": function_result,
                "processing_time_ms": processing_time
            }
            
        except Exception as e:
            processing_time = int((time.time() - start_time) * 1000)
            logger.error(f"❌ Failed to process with functions: {str(e)}")
            
            return {
                "answer": "Xin lỗi, tôi gặp vấn đề khi xử lý câu hỏi của bạn. Vui lòng thử lại sau.",
                "function_called": None,
                "function_result": None,
                "processing_time_ms": processing_time,
                "error": str(e)
            }
    
    async def answer_with_vision(
        self,
        question: str,
        vision_context: Dict,
        user_context: Optional[Dict] = None,
        top_k: int = 2,
        score_threshold: float = 0.30
    ) -> Dict:
        """
        Answer question about food from vision analysis (⭐ NEW - Task 8!)
        
        Workflow:
        1. User uploads image → Vision identifies food
        2. User asks follow-up question → Uses vision context + RAG
        3. Generate answer combining both sources
        
        Args:
            question: User's question about the analyzed food
            vision_context: Vision analysis result from /vision/analyze
            user_context: Optional user info (weight, goals, etc.)
            top_k: Number of additional documents to retrieve (default: 2)
            score_threshold: Lower threshold since vision provides main context
        
        Returns:
            Dict with keys:
                - answer: Generated answer text
                - vision_food: Food name from vision
                - sources: Additional RAG sources
                - processing_time_ms: Total processing time
        
        Example:
            >>> vision_result = {"food_name": "Phở bò", "database_match": {...}}
            >>> result = await chat.answer_with_vision("Bao nhiêu calo?", vision_result)
            >>> print(result['answer'])
            'Phở bò có khoảng 450 calories cho một tô vừa (500g)...'
        """
        start_time = time.time()
        
        if not question or not question.strip():
            logger.warning("Empty question provided")
            return {
                "answer": "Xin lỗi, tôi cần một câu hỏi cụ thể để trả lời.",
                "vision_food": vision_context.get('food_name', 'N/A'),
                "sources": [],
                "processing_time_ms": 0
            }
        
        logger.info(f"🖼️  Processing question with vision context: {question[:100]}...")
        logger.info(f"   Vision food: {vision_context.get('food_name', 'N/A')}")
        
        try:
            # Step 1: Get food name from vision for additional RAG search
            food_name = vision_context.get('food_name', '')
            db_match = vision_context.get('database_match') or {}
            has_structured_nutrition = bool(db_match.get('nutrition'))
            skip_supplementary_retrieval = (
                has_structured_nutrition and self._is_direct_nutrition_question(question)
            )
            
            # Step 2: Retrieve additional documents (optional, lower priority)
            # Vision already provides main info, RAG supplements with details
            docs = []
            if food_name and not skip_supplementary_retrieval:
                processed_query = self.preprocess_query(f"{food_name} {question}")
                logger.debug(f"📚 Retrieving additional context for: {processed_query}")
                
                docs = self.retrieval.search(
                    query=processed_query,
                    top_k=top_k,
                    score_threshold=score_threshold
                )
                
                logger.info(f"   Retrieved {len(docs)} supplementary documents")
            elif skip_supplementary_retrieval:
                logger.info("   Using structured vision nutrition directly, skipping supplementary RAG retrieval")
            
            # Step 3: Build prompt with vision context
            from app.prompts.chatbot_prompt import build_prompt_with_vision
            
            prompt = build_prompt_with_vision(
                question=question,
                vision_context=vision_context,
                context_docs=docs,
                user_context=user_context
            )
            
            logger.debug(f"   Prompt length: {len(prompt)} chars")
            
            # Step 4: Generate answer
            logger.debug("🧠 Generating answer with Gemini (vision mode)...")
            response = await self._call_generate_content(
                self.model,
                prompt,
                generation_config={
                    "temperature": 0.7,
                    "max_output_tokens": 500,
                    "top_p": 0.95,
                    "top_k": 40
                }
            )
            
            answer_text = response.text
            
            # Calculate processing time
            processing_time = int((time.time() - start_time) * 1000)
            
            logger.info(f"✅ Answer with vision generated in {processing_time}ms")
            
            return {
                "answer": answer_text,
                "vision_food": food_name,
                "sources": [
                    {
                        "title": doc["title"],
                        "relevance_score": doc["score"]
                    }
                    for doc in docs
                ],
                "processing_time_ms": processing_time,
                "retrieved_docs": len(docs)
            }
            
        except Exception as e:
            processing_time = int((time.time() - start_time) * 1000)
            logger.error(f"❌ Failed to answer with vision: {str(e)}")
            
            # Graceful fallback
            return {
                    "answer": "Xin lỗi, tôi gặp vấn đề khi xử lý câu hỏi của bạn. Vui lòng thử lại sau.",
                "vision_food": vision_context.get('food_name', 'N/A'),
                "sources": [],
                "processing_time_ms": processing_time,
                "error": str(e)
            }


def get_chat_service(
    api_key: str,
    retrieval_service: RetrievalService
) -> ChatService:
    """
    Factory function to get ChatService instance
    
    Args:
        api_key: Google AI API key
        retrieval_service: Configured RetrievalService
    
    Returns:
        Configured ChatService instance
    """
    return ChatService(api_key, retrieval_service)
