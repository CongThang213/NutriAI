#!/usr/bin/env python3
"""
Seed Qdrant vector database with food and recipe data
Uses local embeddings (sentence-transformers)
"""

import sys
import os
from pathlib import Path

# Sửa lỗi đường dẫn /app của Docker để chạy được trên Windows
current_dir = Path(__file__).parent
parent_dir = current_dir.parent
sys.path.insert(0, str(parent_dir))

import asyncio
import httpx
from app.services.local_embedding_service import get_local_embedding_service
from app.services.retrieval_service import RetrievalService

# Ép mặc định về localhost để chạy local trên Windows
BACKEND_URL = os.getenv('BACKEND_URL', 'http://localhost:8000')


async def fetch_foods():
    """Fetch all foods from backend with pagination"""
    print(f"📥 Fetching foods from database at {BACKEND_URL}...")
    all_foods = []
    skip = 0
    limit = 100
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        while True:
            try:
                response = await client.get(
                f"{BACKEND_URL}/api/v1/foods?skip={skip}&limit={limit}&verified_only=false"
            )
                if response.status_code != 200:
                    if skip == 0:
                        print(f"❌ Error fetching foods: {response.status_code}")
                    break
                
                data = response.json()
                foods = data.get('foods', [])
                all_foods.extend(foods)
                
                total = data.get('total', 0)
                if len(all_foods) >= total or len(foods) < limit:
                    break
                skip += limit
            except Exception as e:
                print(f"❌ Connection error (Foods): {e}. Backend PostgreSQL đã bật chưa?")
                break
                
    print(f"✅ Fetched {len(all_foods)} foods")
    return all_foods


async def fetch_recipes():
    """Fetch all recipes from backend with pagination"""
    print(f"\n📥 Fetching recipes from database at {BACKEND_URL}...")
    all_recipes = []
    skip = 0
    limit = 100
    
    async with httpx.AsyncClient(timeout=30.0) as client:
        while True:
            try:
                response = await client.get(
                f"{BACKEND_URL}/api/v1/recipes?skip={skip}&limit={limit}"
            )
                if response.status_code != 200:
                    if skip == 0:
                        print(f"❌ Error fetching recipes: {response.status_code}")
                    break
                
                recipes = response.json()
                if not isinstance(recipes, list):
                    break
                    
                all_recipes.extend(recipes)
                if len(recipes) < limit:
                    break
                skip += limit
            except Exception as e:
                print(f"❌ Connection error (Recipes): {e}")
                break
                
    print(f"✅ Fetched {len(all_recipes)} recipes")
    return all_recipes


def prepare_food_documents(foods):
    """Prepare food data for embedding"""
    documents = []
    for food in foods:
        food_id = food.get('food_id')
        if not food_id: continue
            
        content = f"""
        {food.get('name_vi', '')} ({food.get('name_en', '')})
        Nutrition per 100g:
        - Calories: {food.get('calories_per_100g', 0)} kcal
        - Protein: {food.get('protein_per_100g', 0)}g
        - Carbs: {food.get('carbs_per_100g', 0)}g
        - Fat: {food.get('fat_per_100g', 0)}g
        - Fiber: {food.get('fiber_per_100g', 0)}g
        Category: {food.get('category', 'Unknown')}
        Description: {food.get('description', '')}
        """.strip()
        
        documents.append({
            'id': food_id,
            'title': f"{food.get('name_vi', '')} - {food.get('name_en', '')}",
            'content': content,
            'source': 'foods_database',
            'type': 'food',
            'category': food.get('category', 'Unknown'),
            'calories': food.get('calories_per_100g', 0),
            'protein': food.get('protein_per_100g', 0),
            'carbs': food.get('carbs_per_100g', 0),
            'fat': food.get('fat_per_100g', 0)
        })
    return documents


def prepare_recipe_documents(recipes):
    """Prepare recipe data for embedding"""
    documents = []
    for recipe in recipes:
        recipe_id = recipe.get('recipe_id')
        if not recipe_id: continue
            
        instructions_steps = recipe.get('instructions_steps', [])
        if isinstance(instructions_steps, list):
            instructions_text = ' '.join([step.get('text', '') for step in instructions_steps])
        else:
            instructions_text = str(recipe.get('instructions', ''))
        
        content = f"""
        Recipe: {recipe.get('name_vi', '')} ({recipe.get('name_en', '')})
        Description: {recipe.get('description', '')}
        Category: {recipe.get('category', '')}
        Cuisine: {recipe.get('cuisine_type', '')}
        Nutrition per serving:
        - Calories: {recipe.get('calories_per_serving', 0)} kcal
        Servings: {recipe.get('servings', 1)}
        Prep time: {recipe.get('prep_time_minutes', 0)} mins
        Cook time: {recipe.get('cook_time_minutes', 0)} mins
        Difficulty: {recipe.get('difficulty_level', 'easy')}
        Instructions: {instructions_text[:300]}
        Tags: {', '.join(recipe.get('tags', []))}
        """.strip()
        
        documents.append({
            'id': recipe_id,
            'title': f"Recipe: {recipe.get('name_vi', '')} - {recipe.get('name_en', '')}",
            'content': content,
            'source': 'recipes_database',
            'type': 'recipe',
            'category': recipe.get('category', ''),
            'calories': float(recipe.get('calories_per_serving', 0)),
            'servings': recipe.get('servings', 1),
            'difficulty': recipe.get('difficulty_level', 'easy')
        })
    return documents


async def seed_database():
    """Main seeding function"""
    print("""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
🌱 SEEDING QDRANT WITH FOOD & RECIPE DATA (LOCAL)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    """)
    
    print("🔧 Initializing services...")
    embedding_service = get_local_embedding_service()
    
    # Đổi qdrant URL thành localhost
    qdrant_url = os.getenv('QDRANT_URL', 'http://localhost:6333')
    retrieval_service = RetrievalService(qdrant_url=qdrant_url, embedding_service=embedding_service)
    print(f"✅ Services ready (embedding dimension: {embedding_service.get_embedding_dimension()}D)")
    
    foods = await fetch_foods()
    recipes = await fetch_recipes()
    
    if not foods and not recipes:
        print("\n❌ No data to seed! (Database Backend có thể đang trống)")
        return
    
    print("\n📦 Preparing documents...")
    food_docs = prepare_food_documents(foods)
    recipe_docs = prepare_recipe_documents(recipes)
    all_docs = food_docs + recipe_docs
    print(f"✅ Prepared {len(all_docs)} total docs")
    
    print("\n💾 Storing in Qdrant (this may take 30-60 seconds)...")
    try:
        count = retrieval_service.add_documents(all_docs)
        print(f"✅ Successfully stored {count} documents in Qdrant!")
    except Exception as e:
        print(f"❌ Error storing documents: {e}")
        return
    
    print("\n🔍 Verifying storage...")
    collection_info = retrieval_service.get_collection_info()
    points_count = collection_info.get('vectors_count', 0)
    print(f"✅ Qdrant now contains {points_count} vectors")
    
    print(f"""
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
✅ SEEDING COMPLETE! READY FOR CHAT AI 🚀
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    """)

if __name__ == "__main__":
    asyncio.run(seed_database())