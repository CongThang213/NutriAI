"""
Function Calling Tools - Production Implementation
6 tools for intelligent chatbot actions
"""

from typing import Dict, Any, Optional, List
import logging
import httpx
import os
import json
import re
from datetime import date, timedelta
from pathlib import Path

from app.config import settings

logger = logging.getLogger(__name__)


def _normalize_backend_api_base(raw_url: Optional[str]) -> str:
    base = (raw_url or "http://backend:8000/api/v1").rstrip("/")
    if base.endswith("/api/v1"):
        return base
    return f"{base}/api/v1"


# Backend API configuration
BACKEND_API = _normalize_backend_api_base(os.getenv('BACKEND_API_URL'))
DEFAULT_TIMEOUT = 10.0

UNIT_TO_GRAMS = {
    "g": 1.0,
    "gram": 1.0,
    "grams": 1.0,
    "kg": 1000.0,
    "ml": 1.0,
    "bowl": 400.0,
    "plate": 350.0,
    "cup": 240.0,
    "piece": 100.0,
    "serving": 100.0,
}

GOAL_FIELD_MAP = {
    "daily_calories": "daily_calorie_target",
    "protein_target": "protein_target_g",
    "carbs_target": "carbs_target_g",
    "fat_target": "fat_target_g",
}


def _load_food_alias_reverse_map() -> Dict[str, str]:
    alias_map: Dict[str, str] = {}
    try:
        synonyms_path = Path(__file__).parent.parent / "data" / "food_synonyms.json"
        if not synonyms_path.exists():
            return alias_map

        with open(synonyms_path, "r", encoding="utf-8") as f:
            raw = json.load(f)

        for _, group in raw.items():
            for canonical, aliases in group.items():
                canonical_key = canonical.strip().lower()
                alias_map[canonical_key] = canonical
                for alias in aliases:
                    alias_map[alias.strip().lower()] = canonical
    except Exception as exc:
        logger.warning("Failed loading food alias map: %s", exc)

    return alias_map


FOOD_ALIAS_REVERSE_MAP = _load_food_alias_reverse_map()


# ============================================================================
# TOOL DECLARATIONS (for Gemini API)
# ============================================================================

WRITE_TOOL_NAMES = {
    "log_food",
    "adjust_goal",
    "regenerate_meal_plan",
    "set_health_status",
    "add_water_log",
}

TOOLS = {
    "function_declarations": [
        {
            "name": "search_food",
            "description": "Search NutriAI's database of 839 foods and recipes. Use when user asks about specific foods, nutrients, or ingredients. Examples: 'Find high protein foods', 'Tìm thực phẩm giàu vitamin C', 'Show me chicken recipes'",
            "parameters": {
                "type": "object",
                "properties": {
                    "criteria": {
                        "type": "string",
                        "description": "Search criteria: food name, nutrient (protein, vitamin C, iron), category (seafood, vegetables), or description"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Number of results to return (typical: 3-5)"
                    }
                },
                "required": ["criteria"]
            }
        },
        {
            "name": "log_food",
            "description": "Log food intake to user's daily nutrition tracker. ALWAYS call this function when user mentions eating/drinking something. Extract parameters from context. Examples: 'I just ate a bowl of phở' → log_food('phở', 1, 'bowl', 'snack'); 'Tôi vừa ăn 2 tô phở' → log_food('phở', 2, 'bowl', 'lunch'); 'I had chicken rice for lunch' → log_food('chicken rice', 1, 'plate', 'lunch'). If meal_type not specified, infer from time or use 'snack'.",
            "parameters": {
                "type": "object",
                "properties": {
                    "food_name": {
                        "type": "string",
                        "description": "Name of food/drink consumed (Vietnamese or English)"
                    },
                    "amount": {
                        "type": "number",
                        "description": "Quantity consumed (extract from context, default: 1)"
                    },
                    "unit": {
                        "type": "string",
                        "description": "Unit of measurement: 'g', 'ml', 'bowl', 'plate', 'cup', 'piece', 'serving'"
                    },
                    "meal_type": {
                        "type": "string",
                        "description": "Meal type: 'breakfast', 'lunch', 'dinner', 'snack' (infer or default: 'snack')"
                    }
                },
                "required": ["food_name", "amount", "unit", "meal_type"]
            }
        },
        {
            "name": "find_alternatives",
            "description": "Find alternative foods that match specific criteria (lower calories, higher protein, less carbs, etc). Use when user asks to replace a food or find healthier options",
            "parameters": {
                "type": "object",
                "properties": {
                    "food_name": {
                        "type": "string",
                        "description": "Original food name to find alternatives for"
                    },
                    "criteria": {
                        "type": "string",
                        "description": "Criteria for alternatives: 'lower calories', 'higher protein', 'less carbs', 'more fiber', 'healthier'"
                    },
                    "limit": {
                        "type": "integer",
                        "description": "Number of alternatives (1-5)"
                    }
                },
                "required": ["food_name", "criteria"]
            }
        },
        {
            "name": "adjust_goal",
            "description": "Update user's nutrition goals (daily calories, protein, carbs, fat targets). Use when user wants to change their targets",
            "parameters": {
                "type": "object",
                "properties": {
                    "goal_type": {
                        "type": "string",
                        "description": "Type of goal: 'daily_calories', 'protein_target', 'carbs_target', 'fat_target'"
                    },
                    "target_value": {
                        "type": "number",
                        "description": "New target value (in appropriate units: kcal for calories, g for macros)"
                    }
                },
                "required": ["goal_type", "target_value"]
            }
        },
        {
            "name": "regenerate_meal_plan",
            "description": "Generate a new meal plan for N days. Use when user asks to create/regenerate meal plan",
            "parameters": {
                "type": "object",
                "properties": {
                    "days": {
                        "type": "number",
                        "description": "Number of days for meal plan (1-14)"
                    },
                    "preferences": {
                        "type": "string",
                        "description": "Dietary preferences: 'vegetarian', 'vegan', 'low-carb', 'high-protein', etc"
                    }
                },
                "required": ["days"]
            }
        },
        {
            "name": "get_progress_insight",
            "description": "Get nutrition analytics and progress insights. Use when user asks about their progress, trends, or statistics",
            "parameters": {
                "type": "object",
                "properties": {
                    "timeframe": {
                        "type": "string",
                        "description": "Time period: 'today', 'this_week', 'this_month', 'last_7_days', 'last_30_days'"
                    }
                },
                "required": ["timeframe"]
            }
        },
        {
            "name": "get_weekly_insights",
            "description": "Get AI-powered weekly nutrition summary with highlights, concerns, and recommendations. Use when user asks 'How did I do this week?', 'Weekly summary', 'Tuần này thế nào?', 'Tổng kết tuần'",
            "parameters": {
                "type": "object",
                "properties": {
                    "language": {
                        "type": "string",
                        "description": "Language for insights: 'vi' (Vietnamese) or 'en' (English). Default: 'vi'"
                    }
                },
                "required": []
            }
        },
        {
            "name": "get_goal_analysis",
            "description": "Get AI-powered analysis of goal progress. Use when user asks about goal status: 'Am I reaching my goal?', 'Goal progress', 'Mục tiêu của mình thế nào?', 'Đã giảm được bao nhiêu?'",
            "parameters": {
                "type": "object",
                "properties": {
                    "language": {
                        "type": "string",
                        "description": "Language for insights: 'vi' or 'en'. Default: 'vi'"
                    }
                },
                "required": []
            }
        },
        {
            "name": "get_nutrition_trends",
            "description": "Get AI-powered nutrition trend analysis over time. Use when user asks about patterns: 'What are my eating patterns?', 'Nutrition trends', 'Xu hướng ăn uống', 'Tháng này ăn thế nào?'",
            "parameters": {
                "type": "object",
                "properties": {
                    "days": {
                        "type": "integer",
                        "description": "Number of days to analyze (7-90). Default: 30"
                    },
                    "language": {
                        "type": "string",
                        "description": "Language for insights: 'vi' or 'en'. Default: 'vi'"
                    }
                },
                "required": []
            }
        },
        {
            "name": "get_health_meal_suggestions",
            "description": "Get recovery-friendly meal suggestions when the user is sick or in recovery mode",
            "parameters": {
                "type": "object",
                "properties": {
                    "language": {
                        "type": "string",
                        "description": "Language for suggestions: 'vi' or 'en'. Default: 'vi'"
                    }
                },
                "required": []
            }
        },
        {
            "name": "set_health_status",
            "description": "Update the user's health status for sick mode or recovery mode",
            "parameters": {
                "type": "object",
                "properties": {
                    "health_status": {
                        "type": "string",
                        "enum": ["normal", "sick_light", "sick_moderate", "recovery"]
                    }
                },
                "required": ["health_status"]
            }
        },
        {
            "name": "get_water_summary",
            "description": "Get the user's hydration summary and water tracking status",
            "parameters": {
                "type": "object",
                "properties": {},
                "required": []
            }
        },
        {
            "name": "add_water_log",
            "description": "Log water intake for the current day",
            "parameters": {
                "type": "object",
                "properties": {
                    "amount_ml": {
                        "type": "number",
                        "description": "Amount of water in milliliters"
                    }
                },
                "required": ["amount_ml"]
            }
        }
    ]
}


# ============================================================================
# TOOL IMPLEMENTATIONS
# ============================================================================

def get_active_tools() -> Dict[str, Any]:
    """Return tool declarations filtered by ENABLE_AI_WRITE_TOOLS."""
    declarations = TOOLS.get("function_declarations", [])
    if settings.ENABLE_AI_WRITE_TOOLS:
        return {"function_declarations": list(declarations)}
    filtered = [d for d in declarations if d.get("name") not in WRITE_TOOL_NAMES]
    return {"function_declarations": filtered}


class FunctionCallingTools:
    """Collection of function calling tool implementations"""
    
    def __init__(self, retrieval_service):
        """
        Initialize tools with necessary services
        
        Args:
            retrieval_service: RetrievalService for RAG operations
        """
        self.retrieval = retrieval_service
        logger.info("✅ Function Calling Tools initialized")

    def _build_auth_headers(self, user_token: Optional[str]) -> Dict[str, str]:
        if not user_token:
            return {}
        return {"Authorization": f"Bearer {user_token}"}

    async def _request_backend(
        self,
        method: str,
        path: str,
        *,
        user_token: Optional[str] = None,
        json_payload: Optional[Dict[str, Any]] = None,
        params: Optional[Dict[str, Any]] = None,
    ) -> Dict[str, Any]:
        url = f"{BACKEND_API}{path}"
        headers = self._build_auth_headers(user_token)

        try:
            async with httpx.AsyncClient(timeout=DEFAULT_TIMEOUT) as client:
                response = await client.request(
                    method,
                    url,
                    headers=headers,
                    json=json_payload,
                    params=params,
                )
        except Exception as exc:
            logger.error("❌ Backend request failed %s %s: %s", method, path, exc)
            return {
                "success": False,
                "error": "Backend service unavailable",
                "status_code": 503,
            }

        if response.status_code >= 400:
            detail: Any
            try:
                detail = response.json().get("detail", response.text)
            except Exception:
                detail = response.text

            return {
                "success": False,
                "error": str(detail),
                "status_code": response.status_code,
            }

        try:
            payload = response.json()
        except Exception:
            return {
                "success": False,
                "error": "Invalid JSON response from backend",
                "status_code": 502,
            }

        return {
            "success": True,
            "data": payload,
            "status_code": response.status_code,
        }

    @staticmethod
    def _convert_amount_to_grams(amount: float, unit: str) -> float:
        unit_normalized = (unit or "serving").strip().lower()
        multiplier = UNIT_TO_GRAMS.get(unit_normalized, UNIT_TO_GRAMS["serving"])
        return round(float(amount) * multiplier, 2)

    @staticmethod
    def _normalize_food_query(query: str) -> str:
        q = (query or "").strip().lower()
        q = re.sub(r"\s+", " ", q)
        return q

    @classmethod
    def _expand_food_search_queries(cls, food_name: str) -> List[str]:
        base = cls._normalize_food_query(food_name)
        if not base:
            return []

        candidates: List[str] = [base]

        canonical = FOOD_ALIAS_REVERSE_MAP.get(base)
        if canonical:
            candidates.append(canonical)

        # Try to expand token-wise aliases, e.g. "pho bo" -> "phở bò"
        tokens = base.split(" ")
        expanded_tokens: List[str] = []
        changed = False
        for token in tokens:
            mapped = FOOD_ALIAS_REVERSE_MAP.get(token)
            if mapped:
                expanded_tokens.append(mapped)
                changed = True
            else:
                expanded_tokens.append(token)
        if changed:
            candidates.append(" ".join(expanded_tokens))

        # De-duplicate preserving order
        deduped: List[str] = []
        for candidate in candidates:
            normalized = candidate.strip()
            if normalized and normalized not in deduped:
                deduped.append(normalized)
        return deduped
    
    def search_food(self, criteria: str, limit: int = 5) -> Dict[str, Any]:
        """
        Search nutrition database using RAG
        
        Args:
            criteria: Search criteria (food name, nutrient, category)
            limit: Maximum number of results
        
        Returns:
            Dict with success status and results list
        """
        try:
            logger.info(f"🔍 Tool: search_food('{criteria}', limit={limit})")
            
            results = self.retrieval.search(
                query=criteria,
                top_k=limit,
                score_threshold=0.35
            )
            
            formatted = []
            for r in results:
                formatted.append({
                    "title": r.get('title', ''),
                    "content": r.get('content', '')[:300],
                    "score": round(r.get('score', 0), 3)
                })
            
            logger.info(f"   Found {len(formatted)} results")
            return {
                "success": True,
                "results": formatted,
                "count": len(formatted)
            }
            
        except Exception as e:
            logger.error(f"❌ search_food error: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def log_food(
        self,
        food_name: str,
        amount: float,
        unit: str,
        meal_type: str,
        user_id: Optional[str] = None,
        user_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Log food intake via backend API
        
        Args:
            food_name: Name of food/drink
            amount: Quantity
            unit: Unit of measurement
            meal_type: Meal type (breakfast/lunch/dinner/snack)
            user_id: User ID (optional, from JWT token)
        
        Returns:
            Dict with success status and logged item details
        """
        try:
            logger.info(f"📝 Tool: log_food('{food_name}', {amount}{unit}, {meal_type})")
            
            if not user_token:
                return {
                    "success": False,
                    "error": "Authentication required to log food",
                    "status_code": 401,
                }

            matched_payload: Dict[str, Any] = {}
            search_result: Dict[str, Any] = {"success": False, "status_code": 404}
            search_queries = self._expand_food_search_queries(food_name)
            logger.info("   Search candidates: %s", search_queries)

            for candidate in search_queries:
                search_result = await self._request_backend(
                    "POST",
                    "/nutrition/search",
                    json_payload={
                        "query": candidate,
                        "return_top_k": False,
                        "item_types": ["food", "recipe"],
                    },
                )

                if not search_result["success"]:
                    continue

                payload = search_result["data"]
                if payload.get("matched"):
                    matched_payload = payload
                    break

            # Fallback: ask backend for top-k candidates with a relaxed threshold.
            if not matched_payload:
                for candidate in search_queries:
                    fallback_result = await self._request_backend(
                        "POST",
                        "/nutrition/search",
                        json_payload={
                            "query": candidate,
                            "return_top_k": True,
                            "limit": 3,
                            "threshold": 65,
                            "item_types": ["food", "recipe"],
                        },
                    )
                    if not fallback_result.get("success"):
                        continue

                    candidates = fallback_result.get("data", {}).get("candidates") or []
                    if not candidates:
                        continue

                    best = candidates[0]
                    if float(best.get("similarity_score") or 0) < 72:
                        continue

                    matched_payload = {
                        "matched": True,
                        "item_type": best.get("item_type"),
                        "item_id": best.get("item_id"),
                        "item_name": best.get("item_name"),
                    }
                    break

            if not matched_payload:
                if search_result.get("status_code") and search_result.get("status_code") >= 500:
                    return search_result

                return {
                    "success": False,
                    "error": f"No nutrition item matched '{food_name}'",
                    "status_code": 404,
                    "search_candidates": search_queries,
                }

            if not matched_payload.get("matched"):
                return {
                    "success": False,
                    "error": f"No nutrition item matched '{food_name}'",
                    "status_code": 404,
                }

            portion_grams = self._convert_amount_to_grams(amount, unit)
            log_payload = {
                "item_id": matched_payload.get("item_id"),
                "item_type": matched_payload.get("item_type"),
                "meal_type": meal_type,
                "meal_date": date.today().isoformat(),
                "quantity": 1,
                "portion_grams": portion_grams,
                "notes": f"Logged from chat: {amount} {unit}",
            }

            log_result = await self._request_backend(
                "POST",
                "/food-logs/",
                user_token=user_token,
                json_payload=log_payload,
            )
            if not log_result["success"]:
                return log_result

            return {
                "success": True,
                "message": f"Logged {amount} {unit} of {food_name} for {meal_type}",
                "matched_item": {
                    "item_type": matched_payload.get("item_type"),
                    "item_id": matched_payload.get("item_id"),
                    "item_name": matched_payload.get("item_name"),
                },
                "portion_grams": portion_grams,
                "log": log_result["data"],
            }
            
        except Exception as e:
            logger.error(f"❌ log_food error: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def find_alternatives(
        self,
        food_name: str,
        criteria: str,
        limit: int = 5
    ) -> Dict[str, Any]:
        """
        Find food alternatives using RAG
        
        Args:
            food_name: Original food to find alternatives for
            criteria: Search criteria (healthier, lower calories, etc)
            limit: Maximum number of alternatives
        
        Returns:
            Dict with success status and alternatives list
        """
        try:
            logger.info(f"🔄 Tool: find_alternatives('{food_name}', '{criteria}', limit={limit})")
            
            # Search with combined query
            search_query = f"{food_name} alternatives {criteria}"
            results = self.retrieval.search(
                query=search_query,
                top_k=limit,
                score_threshold=0.30
            )
            
            alternatives = []
            for r in results:
                alternatives.append({
                    "name": r.get('title', ''),
                    "info": r.get('content', '')[:200],
                    "relevance": round(r.get('score', 0), 3)
                })
            
            logger.info(f"   Found {len(alternatives)} alternatives")
            return {
                "success": True,
                "original_food": food_name,
                "criteria": criteria,
                "alternatives": alternatives,
                "count": len(alternatives)
            }
            
        except Exception as e:
            logger.error(f"❌ find_alternatives error: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def adjust_goal(
        self,
        goal_type: str,
        target_value: float,
        user_id: Optional[str] = None,
        user_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Update user nutrition goals via backend API
        
        Args:
            goal_type: Type of goal (daily_calories, protein_target, etc)
            target_value: New target value
            user_id: User ID (optional, from JWT token)
        
        Returns:
            Dict with success status and updated goal details
        """
        try:
            logger.info(f"🎯 Tool: adjust_goal('{goal_type}', {target_value})")
            
            if not user_token:
                return {
                    "success": False,
                    "error": "Authentication required to adjust goals",
                    "status_code": 401,
                }

            target_field = GOAL_FIELD_MAP.get(goal_type)
            if not target_field:
                return {
                    "success": False,
                    "error": f"Unsupported goal_type '{goal_type}'",
                    "status_code": 400,
                }

            active_goal = await self._request_backend(
                "GET",
                "/users/me/goals/active",
                user_token=user_token,
            )
            if not active_goal["success"]:
                return active_goal

            goal_id = active_goal["data"].get("goal_id")
            if not goal_id:
                return {
                    "success": False,
                    "error": "No active goal found",
                    "status_code": 404,
                }

            patch_result = await self._request_backend(
                "PATCH",
                f"/users/me/goals/{goal_id}",
                user_token=user_token,
                json_payload={target_field: target_value},
            )
            if not patch_result["success"]:
                return patch_result

            return {
                "success": True,
                "message": f"Goal updated: {goal_type} -> {target_value}",
                "updated_goal": patch_result["data"],
            }
            
        except Exception as e:
            logger.error(f"❌ adjust_goal error: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def regenerate_meal_plan(
        self,
        days: int,
        preferences: Optional[str] = None,
        user_id: Optional[str] = None,
        user_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Generate new meal plan via backend API
        
        Args:
            days: Number of days for meal plan
            preferences: Dietary preferences (vegetarian, vegan, etc)
            user_id: User ID (optional, from JWT token)
        
        Returns:
            Dict with success status and plan details
        """
        try:
            logger.info(f"📅 Tool: regenerate_meal_plan(days={days}, preferences='{preferences}')")
            
            if not user_token:
                return {
                    "success": False,
                    "error": "Authentication required to regenerate meal plans",
                    "status_code": 401,
                }

            safe_days = max(1, min(30, int(days)))
            plan_name = f"AI Meal Plan {date.today().isoformat()}"

            params = {
                "plan_name": plan_name,
                "days": safe_days,
            }
            if preferences:
                params["tags"] = preferences

            plan_result = await self._request_backend(
                "POST",
                "/meal-plans/generate",
                user_token=user_token,
                params=params,
            )
            if not plan_result["success"]:
                return plan_result

            return {
                "success": True,
                "message": f"Generated new {safe_days}-day meal plan",
                "plan": plan_result["data"],
            }
            
        except Exception as e:
            logger.error(f"❌ regenerate_meal_plan error: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def get_progress_insight(
        self,
        timeframe: str,
        user_id: Optional[str] = None,
        user_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Get nutrition analytics and insights via backend API
        
        Args:
            timeframe: Time period (today, this_week, this_month, etc)
            user_id: User ID (optional, from JWT token)
        
        Returns:
            Dict with success status and analytics data
        """
        try:
            logger.info(f"📊 Tool: get_progress_insight('{timeframe}')")
            
            if not user_token:
                return {
                    "success": False,
                    "error": "Authentication required to fetch progress insights",
                    "status_code": 401,
                }

            normalized = (timeframe or "last_7_days").strip().lower()
            today = date.today()

            if normalized in {"today"}:
                summary = await self._request_backend(
                    "GET",
                    "/food-logs/summary",
                    user_token=user_token,
                    params={"meal_date": today.isoformat()},
                )
                if not summary["success"]:
                    return summary
                return {
                    "success": True,
                    "timeframe": normalized,
                    "insights": summary["data"],
                }

            if normalized in {"this_week", "last_7_days"}:
                weekly = await self._request_backend(
                    "GET",
                    "/analytics/weekly-summary",
                    user_token=user_token,
                )
                if not weekly["success"]:
                    return weekly
                return {
                    "success": True,
                    "timeframe": normalized,
                    "insights": weekly["data"],
                }

            if normalized in {"this_month", "last_30_days"}:
                start_date = (today - timedelta(days=30)).isoformat()
                trends = await self._request_backend(
                    "GET",
                    "/analytics/nutrition-trends",
                    user_token=user_token,
                    params={
                        "start_date": start_date,
                        "end_date": today.isoformat(),
                        "group_by": "day",
                    },
                )
                if not trends["success"]:
                    return trends
                return {
                    "success": True,
                    "timeframe": normalized,
                    "insights": trends["data"],
                }

            return {
                "success": False,
                "error": f"Unsupported timeframe '{timeframe}'",
                "status_code": 400,
            }
            
        except Exception as e:
            logger.error(f"❌ get_progress_insight error: {str(e)}")
            return {"success": False, "error": str(e)}
    
    async def get_weekly_insights(
        self,
        language: str = "vi",
        user_id: Optional[str] = None,
        user_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Get AI-powered weekly nutrition summary (⭐ Task 11)
        
        Args:
            language: Language for insights (vi/en)
            user_id: User ID (for future token-based auth)
        
        Returns:
            Dict with weekly insights (summary, highlights, concerns, recommendations)
        """
        try:
            logger.info(f"📊 Tool: get_weekly_insights(language='{language}')")
            
            if not user_token:
                return {
                    "success": False,
                    "error": "Authentication required to fetch weekly insights",
                    "status_code": 401,
                }

            from app.services.analytics_insights_service import get_analytics_insights_service

            service = get_analytics_insights_service()
            payload = await service.generate_weekly_insights(user_token=user_token, language=language)
            payload.pop("data", None)
            payload["success"] = True
            return payload
            
        except Exception as e:
            logger.error(f"❌ get_weekly_insights error: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "fallback": "Chưa có đủ dữ liệu để phân tích tuần này" if language == "vi" else "Insufficient data for weekly analysis"
            }
    
    async def get_goal_analysis(
        self,
        language: str = "vi",
        user_id: Optional[str] = None,
        user_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Get AI-powered goal progress analysis (⭐ Task 11)
        
        Args:
            language: Language for insights (vi/en)
            user_id: User ID (for future token-based auth)
        
        Returns:
            Dict with goal analysis (status, progress, recommendations, motivation)
        """
        try:
            logger.info(f"🎯 Tool: get_goal_analysis(language='{language}')")
            
            if not user_token:
                return {
                    "success": False,
                    "error": "Authentication required to fetch goal insights",
                    "status_code": 401,
                }

            from app.services.analytics_insights_service import get_analytics_insights_service

            service = get_analytics_insights_service()
            payload = await service.generate_goal_progress_insights(user_token=user_token, language=language)
            payload.pop("data", None)
            payload["success"] = True
            return payload
            
        except Exception as e:
            logger.error(f"❌ get_goal_analysis error: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "fallback": "Chưa có mục tiêu hoặc dữ liệu để phân tích" if language == "vi" else "No active goal or insufficient data"
            }
    
    async def get_nutrition_trends(
        self,
        days: int = 30,
        language: str = "vi",
        user_id: Optional[str] = None,
        user_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Get AI-powered nutrition trend analysis (⭐ Task 11)
        
        Args:
            days: Number of days to analyze (7-90)
            language: Language for insights (vi/en)
            user_id: User ID (for future token-based auth)
        
        Returns:
            Dict with trend analysis (patterns, statistics, recommendations)
        """
        try:
            logger.info(f"📈 Tool: get_nutrition_trends(days={days}, language='{language}')")
            
            if not user_token:
                return {
                    "success": False,
                    "error": "Authentication required to fetch nutrition trend insights",
                    "status_code": 401,
                }

            safe_days = max(7, min(90, days))
            from app.services.analytics_insights_service import get_analytics_insights_service

            service = get_analytics_insights_service()
            payload = await service.generate_nutrition_trend_insights(
                user_token=user_token,
                days=safe_days,
                language=language,
            )
            payload.pop("data", None)
            payload["success"] = True
            return payload
            
        except Exception as e:
            logger.error(f"❌ get_nutrition_trends error: {str(e)}")
            return {
                "success": False,
                "error": str(e),
                "fallback": "Chưa có đủ dữ liệu để phân tích xu hướng" if language == "vi" else "Insufficient data for trend analysis"
            }

    async def get_health_meal_suggestions(
        self,
        language: str = "vi",
        user_id: Optional[str] = None,
        user_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Get recovery-friendly meal suggestions from backend.
        """
        try:
            logger.info(f"🩺 Tool: get_health_meal_suggestions(language='{language}')")

            if not user_token:
                return {
                    "success": False,
                    "error": "Authentication required to fetch recovery meal suggestions",
                    "status_code": 401,
                }

            result = await self._request_backend(
                "GET",
                "/chat/health-meal-suggestions",
                user_token=user_token,
            )
            if not result["success"]:
                return result

            return {
                "success": True,
                "data": result["data"],
            }

        except Exception as e:
            logger.error(f"❌ get_health_meal_suggestions error: {str(e)}")
            return {"success": False, "error": str(e)}

    async def set_health_status(
        self,
        health_status: str,
        user_id: Optional[str] = None,
        user_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Update user health status via backend API.
        """
        try:
            logger.info(f"🩺 Tool: set_health_status('{health_status}')")

            if not user_token:
                return {
                    "success": False,
                    "error": "Authentication required to update health status",
                    "status_code": 401,
                }

            result = await self._request_backend(
                "PATCH",
                "/chat/health-status",
                user_token=user_token,
                json_payload={"health_status": health_status},
            )
            if not result["success"]:
                return result

            return {
                "success": True,
                "data": result["data"],
            }

        except Exception as e:
            logger.error(f"❌ set_health_status error: {str(e)}")
            return {"success": False, "error": str(e)}

    async def get_water_summary(
        self,
        user_id: Optional[str] = None,
        user_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Get the user's hydration summary from backend.
        """
        try:
            logger.info("💧 Tool: get_water_summary()")

            if not user_token:
                return {
                    "success": False,
                    "error": "Authentication required to fetch water summary",
                    "status_code": 401,
                }

            result = await self._request_backend(
                "GET",
                "/chat/water-summary",
                user_token=user_token,
            )
            if not result["success"]:
                return result

            return {
                "success": True,
                "data": result["data"],
            }

        except Exception as e:
            logger.error(f"❌ get_water_summary error: {str(e)}")
            return {"success": False, "error": str(e)}

    async def add_water_log(
        self,
        amount_ml: float,
        user_id: Optional[str] = None,
        user_token: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Log water intake via backend API.
        """
        try:
            logger.info(f"💧 Tool: add_water_log({amount_ml}ml)")

            if not user_token:
                return {
                    "success": False,
                    "error": "Authentication required to log water",
                    "status_code": 401,
                }

            result = await self._request_backend(
                "POST",
                "/chat/water-log",
                user_token=user_token,
                json_payload={"amount_ml": amount_ml},
            )
            if not result["success"]:
                return result

            return {
                "success": True,
                "data": result["data"],
            }

        except Exception as e:
            logger.error(f"❌ add_water_log error: {str(e)}")
            return {"success": False, "error": str(e)}
    
    def get_function_map(self):
        """
        Get mapping of function names to implementations
        
        Returns:
            Dict mapping function names to callable methods (⭐ Updated - Task 11: 9 tools total)
        """
        all_tools = {
            "search_food": self.search_food,
            "log_food": self.log_food,
            "find_alternatives": self.find_alternatives,
            "adjust_goal": self.adjust_goal,
            "regenerate_meal_plan": self.regenerate_meal_plan,
            "get_progress_insight": self.get_progress_insight,
            # ⭐ NEW - Task 11: Analytics Integration
            "get_weekly_insights": self.get_weekly_insights,
            "get_goal_analysis": self.get_goal_analysis,
            "get_nutrition_trends": self.get_nutrition_trends,
            "get_health_meal_suggestions": self.get_health_meal_suggestions,
            "set_health_status": self.set_health_status,
            "get_water_summary": self.get_water_summary,
            "add_water_log": self.add_water_log,
        }
        if settings.ENABLE_AI_WRITE_TOOLS:
            return all_tools
        return {k: v for k, v in all_tools.items() if k not in WRITE_TOOL_NAMES}
