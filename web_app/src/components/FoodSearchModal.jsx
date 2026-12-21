import React, { useEffect, useMemo, useState } from 'react';
import { Search, X, Plus, Minus, Sparkles, Flame } from 'lucide-react';
import { listFoodsApi, searchFoodsApi } from '../api/foodApi';
import { getApiErrorMessage } from '../api/httpClient';

const FALLBACK_FOOD_IMAGE = 'https://images.unsplash.com/photo-1498837167922-ddd27525d352?auto=format&fit=crop&q=80&w=100';

const aiSuggestions = {
  breakfast: [
    { name: 'Yến mạch với chuối', calories: 250, protein: 6, carbs: 45, fat: 3, items: ['Yến mạch', 'Chuối', 'Sữa hạnh nhân'] },
    { name: 'Trứng ốp la + Bánh mì', calories: 320, protein: 15, carbs: 30, fat: 12, items: ['Trứng', 'Bánh mì'] },
  ],
  lunch: [
    { name: 'Cơm gạo lứt + Ức gà', calories: 450, protein: 35, carbs: 50, fat: 6, items: ['Gạo lứt', 'Ức gà', 'Rau muống'] },
    { name: 'Cá hồi nướng + Salad', calories: 380, protein: 28, carbs: 20, fat: 18, items: ['Cá hồi', 'Cà chua', 'Rau xanh'] },
  ],
  dinner: [
    { name: 'Thịt bò xào + Khoai lang', calories: 400, protein: 30, carbs: 35, fat: 12, items: ['Thịt bò', 'Khoai lang', 'Bông cải'] },
    { name: 'Salad cá hồi', calories: 320, protein: 25, carbs: 15, fat: 16, items: ['Cá hồi', 'Rau xanh', 'Bơ'] },
  ],
};

const FoodSearchModal = ({ isOpen, onClose, mealType, onAddFood }) => {
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedCategory, setSelectedCategory] = useState('All');
  const [selectedFood, setSelectedFood] = useState(null);
  const [quantity, setQuantity] = useState(100);
  const [activeTab, setActiveTab] = useState('search'); // 'search' or 'suggestions'
  const [foods, setFoods] = useState([]);
  const [isLoadingFoods, setIsLoadingFoods] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [requestError, setRequestError] = useState('');

  const categories = useMemo(() => {
    const uniqueCategories = new Set(
      foods
        .map((food) => food?.category)
        .filter(Boolean)
    );

    return ['All', ...Array.from(uniqueCategories)];
  }, [foods]);

  const filteredFoods = foods.filter((food) => {
    const searchName = (food?.name_vi || food?.name_en || '').toLowerCase();
    const matchesSearch = searchName.includes(searchTerm.toLowerCase());
    const matchesCategory = selectedCategory === 'All' || food.category === selectedCategory;

    return matchesSearch && matchesCategory;
  });

  useEffect(() => {
    if (!isOpen || activeTab !== 'search') {
      return undefined;
    }

    let isCurrent = true;
    const timer = setTimeout(async () => {
      setIsLoadingFoods(true);
      setRequestError('');

      try {
        const payload = searchTerm.trim()
          ? await searchFoodsApi(searchTerm.trim(), { limit: 30 })
          : await listFoodsApi({ limit: 30, ...(selectedCategory !== 'All' ? { category: selectedCategory } : {}) });

        if (!isCurrent) {
          return;
        }

        setFoods(Array.isArray(payload?.foods) ? payload.foods : []);
      } catch (error) {
        if (isCurrent) {
          setRequestError(getApiErrorMessage(error, 'Khong the tai danh sach mon an.'));
        }
      } finally {
        if (isCurrent) {
          setIsLoadingFoods(false);
        }
      }
    }, 250);

    return () => {
      isCurrent = false;
      clearTimeout(timer);
    };
  }, [isOpen, activeTab, searchTerm, selectedCategory]);

  useEffect(() => {
    if (!selectedFood) {
      return;
    }

    const selectedFoodStillVisible = foods.some((food) => food.food_id === selectedFood.food_id);
    if (!selectedFoodStillVisible) {
      setSelectedFood(null);
    }
  }, [foods, selectedFood]);

  const resetAndClose = () => {
    setSelectedFood(null);
    setQuantity(100);
    setSearchTerm('');
    setSelectedCategory('All');
    setActiveTab('search');
    setRequestError('');
    onClose();
  };

  const handleAddFood = async () => {
    if (selectedFood) {
      setIsSubmitting(true);
      setRequestError('');

      try {
        await onAddFood(mealType, {
          food: selectedFood,
          quantity,
        });

        resetAndClose();
      } catch (error) {
        setRequestError(getApiErrorMessage(error, 'Khong the them mon an vao bua.'));
      } finally {
        setIsSubmitting(false);
      }
    }
  };

  const handleAISuggestion = async (suggestion) => {
    setIsSubmitting(true);
    setRequestError('');

    try {
      for (const itemName of suggestion.items) {
        const payload = await searchFoodsApi(itemName, { limit: 1 });
        const topFood = payload?.foods?.[0];

        if (topFood) {
          await onAddFood(mealType, {
            food: topFood,
            quantity: 100,
          });
        }
      }

      resetAndClose();
    } catch (error) {
      setRequestError(getApiErrorMessage(error, 'Khong the them goi y nhanh vao bua an.'));
    } finally {
      setIsSubmitting(false);
    }
  };

  if (!isOpen) return null;

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4 !mt-0">
      {/* Backdrop */}
      <div 
        className="absolute inset-0 bg-black/60 backdrop-blur-sm"
        onClick={onClose}
      />

      {/* Modal */}
      <div className="relative bg-slate-50 rounded-2xl w-full max-w-2xl max-h-[85vh] overflow-hidden border border-slate-200 shadow-2xl">
        {/* Header */}
        <div className="flex items-center justify-between p-4 border-b border-slate-200">
          <div>
            <h2 className="text-xl font-bold text-slate-800">Thêm món ăn</h2>
            <p className="text-sm text-slate-500">Bữa {mealType === 'breakfast' ? 'sáng' : mealType === 'lunch' ? 'trưa' : 'tối'}</p>
          </div>
          <button 
            onClick={resetAndClose}
            className="p-2 hover:bg-slate-100 rounded-lg transition-colors"
          >
            <X size={20} className="text-slate-500" />
          </button>
        </div>

        {/* Tabs */}
        <div className="flex border-b border-slate-200">
          <button
            onClick={() => setActiveTab('search')}
            className={`flex-1 py-3 text-sm font-medium transition-colors ${activeTab === 'search' ? 'text-primary border-b-2 border-primary' : 'text-slate-500 hover:text-slate-900'}`}
          >
            Tìm kiếm
          </button>
          <button
            onClick={() => setActiveTab('suggestions')}
            className={`flex-1 py-3 text-sm font-medium transition-colors flex items-center justify-center gap-2 ${activeTab === 'suggestions' ? 'text-primary border-b-2 border-primary' : 'text-slate-500 hover:text-slate-900'}`}
          >
            <Sparkles size={16} /> Gợi ý nhanh
          </button>
        </div>

        {/* Content */}
        <div className="p-4 overflow-y-auto max-h-[calc(85vh-180px)]">
          {requestError && (
            <div className="mb-4 rounded-xl border border-red-500/30 bg-red-500/10 px-3 py-2 text-sm text-red-600">
              {requestError}
            </div>
          )}

          {activeTab === 'search' ? (
            <>
              {/* Search & Filter */}
              <div className="mb-4 space-y-3">
                <div className="relative">
                  <Search size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-slate-500" />
                  <input
                    type="text"
                    placeholder="Tìm món ăn..."
                    value={searchTerm}
                    onChange={(e) => setSearchTerm(e.target.value)}
                    className="w-full bg-slate-50 border border-slate-200 rounded-xl pl-10 pr-4 py-3 text-slate-800 placeholder-slate-400 focus:outline-none focus:border-primary transition-colors"
                  />
                </div>
                <div className="flex gap-2 overflow-x-auto pb-2">
                  {categories.map(cat => (
                    <button
                      key={cat}
                      onClick={() => setSelectedCategory(cat)}
                      className={`px-3 py-1.5 rounded-full text-xs font-medium whitespace-nowrap transition-colors ${selectedCategory === cat ? 'bg-primary text-dark-900' : 'bg-slate-100 text-slate-500 hover:bg-slate-200'}`}
                    >
                      {cat === 'All' ? 'Tất cả' : cat}
                    </button>
                  ))}
                </div>
              </div>

              {/* Food List */}
              <div className="space-y-2">
                {isLoadingFoods && (
                  <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-500">
                    Dang tai danh sach mon an...
                  </div>
                )}

                {!isLoadingFoods && filteredFoods.length === 0 && (
                  <div className="rounded-xl border border-slate-200 bg-slate-50 p-4 text-sm text-slate-500">
                    Khong tim thay mon an phu hop.
                  </div>
                )}

                {filteredFoods.map((food) => (
                  <button
                    key={food.food_id}
                    onClick={() => setSelectedFood(food)}
                    className={`w-full flex items-center gap-3 p-3 rounded-xl transition-all ${selectedFood?.food_id === food.food_id ? 'bg-primary/10 border border-primary' : 'bg-slate-100/50 hover:bg-slate-100 border border-transparent'}`}
                  >
                    <img src={food.image_url || FALLBACK_FOOD_IMAGE} alt={food.name_vi || food.name_en || 'Food'} className="w-12 h-12 rounded-lg object-cover" />
                    <div className="flex-1 text-left">
                      <h4 className="font-bold text-slate-800">{food.name_vi || food.name_en}</h4>
                      <p className="text-xs text-slate-500">{Math.round(Number(food.calories_per_100g || 0))} kcal • 100g</p>
                    </div>
                    <div className="text-right">
                      <div className="text-xs text-slate-500">P: {Number(food.protein_per_100g || 0).toFixed(1)}g</div>
                      <div className="text-xs text-slate-500">C: {Number(food.carbs_per_100g || 0).toFixed(1)}g</div>
                    </div>
                  </button>
                ))}
              </div>

              {/* Selected Food Quantity */}
              {selectedFood && (
                <div className="mt-4 p-4 bg-slate-50 rounded-xl border border-slate-200">
                  <div className="flex items-center gap-3 mb-3">
                    <img src={selectedFood.image_url || FALLBACK_FOOD_IMAGE} alt={selectedFood.name_vi || selectedFood.name_en || 'Food'} className="w-12 h-12 rounded-lg object-cover" />
                    <div>
                      <h4 className="font-bold text-slate-800">{selectedFood.name_vi || selectedFood.name_en}</h4>
                      <p className="text-xs text-slate-500">{Math.round(Number(selectedFood.calories_per_100g || 0))} kcal / 100g</p>
                    </div>
                  </div>
                  <div className="flex items-center justify-between">
                    <span className="text-sm text-slate-500">Số lượng (gram)</span>
                    <div className="flex items-center gap-3">
                      <button
                        onClick={() => setQuantity(Math.max(10, quantity - 10))}
                        className="p-2 bg-slate-100 rounded-lg hover:bg-slate-200"
                      >
                        <Minus size={16} className="text-slate-800" />
                      </button>
                      <input
                        type="number"
                        value={quantity}
                        onChange={(e) => setQuantity(Math.max(1, parseInt(e.target.value) || 1))}
                        className="w-20 bg-slate-100 border border-slate-200 rounded-lg px-3 py-2 text-center text-slate-800 font-bold"
                      />
                      <button
                        onClick={() => setQuantity(quantity + 10)}
                        className="p-2 bg-slate-100 rounded-lg hover:bg-slate-200"
                      >
                        <Plus size={16} className="text-slate-800" />
                      </button>
                    </div>
                  </div>
                  <div className="mt-3 pt-3 border-t border-slate-200 flex justify-between text-sm">
                    <span className="text-slate-500">Tổng:</span>
                    <div className="flex gap-4">
                      <span className="text-orange-700">{Math.round((Number(selectedFood.calories_per_100g || 0) * quantity) / 100)} kcal</span>
                      <span className="text-blue-600">C: {Math.round((Number(selectedFood.carbs_per_100g || 0) * quantity) / 100)}g</span>
                      <span className="text-green-600">P: {Math.round((Number(selectedFood.protein_per_100g || 0) * quantity) / 100)}g</span>
                    </div>
                  </div>
                </div>
              )}
            </>
          ) : (
            /* Suggestions Tab */
            <div className="space-y-4">
              <div className="flex items-center gap-2 text-primary mb-4">
                <Sparkles size={18} />
                <span className="text-sm font-medium">Gợi ý có sẵn cho bữa {mealType === 'breakfast' ? 'sáng' : mealType === 'lunch' ? 'trưa' : 'tối'}</span>
              </div>
              
              {aiSuggestions[mealType]?.map((suggestion, idx) => (
                <button
                  key={idx}
                  onClick={() => handleAISuggestion(suggestion)}
                  disabled={isSubmitting}
                  className="w-full p-4 bg-gradient-to-r from-dark-700 to-slate-50 rounded-xl border border-slate-200 hover:border-primary/50 transition-all text-left group"
                >
                  <div className="flex items-start justify-between mb-2">
                    <h4 className="font-bold text-slate-800 group-hover:text-primary transition-colors">{suggestion.name}</h4>
                    <Plus size={20} className="text-slate-500 group-hover:text-primary transition-colors" />
                  </div>
                  <div className="flex gap-2 flex-wrap mb-3">
                    {suggestion.items.map((item, i) => (
                      <span key={i} className="text-xs bg-slate-50 text-slate-500 px-2 py-1 rounded-full">{item}</span>
                    ))}
                  </div>
                  <div className="flex gap-4 text-xs">
                    <span className="flex items-center gap-1 text-orange-700"><Flame size={12} /> {suggestion.calories} kcal</span>
                    <span className="text-blue-600">C: {suggestion.carbs}g</span>
                    <span className="text-green-600">P: {suggestion.protein}g</span>
                  </div>
                </button>
              ))}

              <div className="mt-6 p-4 bg-blue-500/10 border border-blue-500/20 rounded-xl">
                <div className="flex items-start gap-3">
                  <Sparkles size={18} className="text-blue-600 mt-0.5" />
                  <div>
                      <h4 className="font-bold text-blue-600 text-sm mb-1">Mẹo nhanh</h4>
                    <p className="text-xs text-slate-500">
                      {mealType === 'breakfast' && 'Bữa sáng nên giàu protein và carbs phức hợp để duy trì năng lượng cả ngày.'}
                      {mealType === 'lunch' && 'Bữa trưa nên cân bằng giữa protein và carbs, hạn chết tinh bột để tránh buổi chiều mệt mỏi.'}
                      {mealType === 'dinner' && 'Bữa tối nên nhẹ, giàu protein và rau xanh, tránh carbs để ngủ ngon hơn.'}
                    </p>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>

        {/* Footer */}
        <div className="p-4 border-t border-slate-200">
          <button
            onClick={handleAddFood}
            disabled={!selectedFood || isSubmitting}
            className={`w-full py-3 rounded-xl font-bold transition-all ${selectedFood && !isSubmitting ? 'bg-primary text-dark-900 hover:bg-green-400 shadow-lg shadow-green-900/20' : 'bg-slate-100 text-slate-500 cursor-not-allowed'}`}
          >
            {isSubmitting ? 'Dang xu ly...' : 'Thêm vào bữa ăn'}
          </button>
        </div>
      </div>
    </div>
  );
};

export default FoodSearchModal;