import React, { useCallback, useEffect, useMemo, useState } from 'react';
import { ChevronLeft, ChevronRight, Plus, Trash2, Droplets, CheckCircle, Clock } from 'lucide-react';
import PageTransition from '../components/PageTransition';
import FoodSearchModal from '../components/FoodSearchModal';
import { createFoodLogApi, deleteFoodLogApi, getFoodLogsByDateApi } from '../api/foodLogApi';
import { completeMealPlan, getAllMealPlans } from '../api/mealPlanApi';
import { getApiErrorMessage } from '../api/httpClient';

const DAILY_CALORIE_TARGET = 2100;
const CARB_TARGET_G = 200;
const PROTEIN_TARGET_G = 140;
const FAT_TARGET_G = 65;

const MEAL_IMAGE_BY_TYPE = {
  breakfast: 'https://images.unsplash.com/photo-1484723091739-30a097e8f929?auto=format&fit=crop&q=80&w=200',
  lunch: 'https://images.unsplash.com/photo-1547592166-23ac45744acd?auto=format&fit=crop&q=80&w=200',
  dinner: 'https://images.unsplash.com/photo-1540189549336-e6e99c3679fe?auto=format&fit=crop&q=80&w=200',
  snack: 'https://images.unsplash.com/photo-1499636136210-6f4ee915583e?auto=format&fit=crop&q=80&w=200',
};

const buildEmptyMeals = () => ({
  breakfast: { completed: false, items: [] },
  lunch: { completed: false, items: [] },
  dinner: { completed: false, items: [] },
  snack: { completed: false, items: [] },
});

const toApiDate = (date) => {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
};

const formatDateLabel = (date) => {
  const weekday = new Intl.DateTimeFormat('vi-VN', { weekday: 'long' }).format(date);
  const dayMonth = new Intl.DateTimeFormat('vi-VN', { day: '2-digit', month: '2-digit' }).format(date);
  return `${weekday}, ${dayMonth}`;
};

const PlanPage = () => {
  const [waterIntake, setWaterIntake] = useState(1.25);
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [selectedMealType, setSelectedMealType] = useState('breakfast');
  const [selectedDate, setSelectedDate] = useState(new Date());
  const [meals, setMeals] = useState(buildEmptyMeals);
  const [isCompleted, setIsCompleted] = useState(false);
  const [currentPlanId, setCurrentPlanId] = useState(null);
  const [isLoadingPlan, setIsLoadingPlan] = useState(false);
  const [isMutatingMeals, setIsMutatingMeals] = useState(false);
  const [planError, setPlanError] = useState('');

  const loadMealsForDate = useCallback(async () => {
    const mealDate = toApiDate(selectedDate);
    setIsLoadingPlan(true);
    setPlanError('');

    try {
      const [logs, plans] = await Promise.all([
        getFoodLogsByDateApi(mealDate),
        getAllMealPlans().catch(() => []),
      ]);

      const matchedPlan = Array.isArray(plans)
        ? plans.find((plan) => plan?.start_date <= mealDate && plan?.end_date >= mealDate)
        : null;

      setCurrentPlanId(matchedPlan?.plan_id || null);
      setIsCompleted(Boolean(matchedPlan?.is_completed));

      const nextMeals = buildEmptyMeals();

      logs.forEach((log) => {
        const mealType = nextMeals[log.meal_type] ? log.meal_type : 'snack';
        const calories = Math.round(Number(log.calories || 0));
        const carbsG = Math.round(Number(log.carbs_g || 0));
        const proteinG = Math.round(Number(log.protein_g || 0));
        const fatG = Math.round(Number(log.fat_g || 0));
        const servingSize = Number(log.serving_size_g || 0);
        const quantity = Number(log.quantity || 1);

        nextMeals[mealType].items.push({
          logId: log.log_id,
          name: log.food_name,
          sub: `${servingSize.toFixed(0)}g x ${quantity.toFixed(1)}`,
          carb: `${carbsG}G CARBS`,
          protein: `${proteinG}G PROTEIN`,
          fat: `${fatG}G FAT`,
          carbG: carbsG,
          proteinG,
          fatG,
          cal: calories,
          img: MEAL_IMAGE_BY_TYPE[mealType],
          completed: false,
        });
      });

      setMeals(nextMeals);
    } catch (error) {
      setMeals(buildEmptyMeals());
      setPlanError(getApiErrorMessage(error, 'Khong the tai ke hoach mon an.'));
    } finally {
      setIsLoadingPlan(false);
    }
  }, [selectedDate]);

  // Hàm đánh dấu completed (đặt ngoài useCallback)
  const handleCompleteDay = async () => {
    if (!currentPlanId) {
      setPlanError('Khong tim thay meal plan cho ngay da chon.');
      return;
    }

    setIsLoadingPlan(true);
    setPlanError('');

    try {
      await completeMealPlan(currentPlanId);
      setIsCompleted(true);
    } catch (error) {
      setPlanError(getApiErrorMessage(error, 'Khong the danh dau hoan thanh ngay.'));
    } finally {
      setIsLoadingPlan(false);
    }
  };

  useEffect(() => {
    loadMealsForDate();
  }, [loadMealsForDate]);

  const addWater = (amount) => {
    setWaterIntake((prev) => Math.min(prev + amount, 5));
  };

  const removeWater = (amount) => {
    setWaterIntake((prev) => Math.max(prev - amount, 0));
  };

  const toggleMealItem = (mealType, itemIndex) => {
    setMeals((prev) => ({
      ...prev,
      [mealType]: {
        ...prev[mealType],
        items: prev[mealType].items.map((item, idx) =>
          idx === itemIndex ? { ...item, completed: !item.completed } : item
        ),
      },
    }));
  };

  const getMealCalories = (mealType) => {
    return meals[mealType].items.reduce((total, item) => total + Number(item.cal || 0), 0);
  };

  const getTotalCalories = () => {
    return Object.keys(meals).reduce((total, mealType) => total + getMealCalories(mealType), 0);
  };

  const macroTotals = useMemo(() => {
    return Object.values(meals).reduce(
      (totals, meal) => {
        meal.items.forEach((item) => {
          totals.carbs += Number(item.carbG || 0);
          totals.protein += Number(item.proteinG || 0);
          totals.fat += Number(item.fatG || 0);
        });
        return totals;
      },
      { carbs: 0, protein: 0, fat: 0 }
    );
  }, [meals]);

  const remainingCalories = DAILY_CALORIE_TARGET - getTotalCalories();

  const openAddMealModal = (mealType) => {
    setSelectedMealType(mealType);
    setIsModalOpen(true);
  };

  const handleAddFood = async (mealType, payload) => {
    const foodId = payload?.food?.food_id;
    const servingSizeG = Math.max(1, Number(payload?.quantity || 100));

    if (!foodId) {
      return;
    }

    setIsMutatingMeals(true);
    setPlanError('');

    try {
      await createFoodLogApi({
        food_id: foodId,
        meal_type: mealType,
        meal_date: toApiDate(selectedDate),
        quantity: 1,
        serving_size_g: servingSizeG,
        meal_time: new Date().toTimeString().slice(0, 8),
      });

      await loadMealsForDate();
    } catch (error) {
      setPlanError(getApiErrorMessage(error, 'Khong the them mon an vao ke hoach.'));
      throw error;
    } finally {
      setIsMutatingMeals(false);
    }
  };

  const handleRemoveFood = async (mealType, itemIndex) => {
    const selectedMeal = meals[mealType];
    const selectedItem = selectedMeal?.items?.[itemIndex];

    if (!selectedItem?.logId) {
      return;
    }

    setIsMutatingMeals(true);
    setPlanError('');

    try {
      await deleteFoodLogApi(selectedItem.logId);
      await loadMealsForDate();
    } catch (error) {
      setPlanError(getApiErrorMessage(error, 'Khong the xoa mon an.'));
    } finally {
      setIsMutatingMeals(false);
    }
  };

  const navigateDate = (step) => {
    setSelectedDate((prev) => {
      const next = new Date(prev);
      next.setDate(prev.getDate() + step);
      return next;
    });
  };

  return (
    <PageTransition>
      <div className="min-h-screen bg-dark-900 text-white p-6 md:p-8 pb-24">
        <div className="flex flex-col md:flex-row justify-between items-start md:items-end mb-8 gap-4">
          <div>
            <div className="text-primary text-sm font-semibold mb-1 uppercase tracking-wide">● Theo doi thuc te</div>
            <h1 className="text-3xl font-bold">Kế hoạch hôm nay</h1>
            <p className="text-gray-400 mt-1">{formatDateLabel(selectedDate)} • Mục tiêu: Giảm cân</p>
            <div className="mt-2 flex flex-wrap gap-2 text-xs">
              <span className={`rounded-full border px-3 py-1 ${currentPlanId ? 'border-green-500/30 bg-green-500/10 text-green-300' : 'border-yellow-500/30 bg-yellow-500/10 text-yellow-200'}`}>
                {currentPlanId ? 'Meal plan da duoc dong bo' : 'Chua co meal plan cho ngay nay'}
              </span>
              <span className="rounded-full border border-blue-500/30 bg-blue-500/10 px-3 py-1 text-blue-200">
                Nuoc uong chi luu tren trinh duyet hien tai
              </span>
            </div>
          </div>

          <div className="flex bg-dark-800 rounded-xl p-2 gap-2 items-center">
            <button
              onClick={handleCompleteDay}
              className={`px-3 py-2 rounded-lg font-semibold text-sm ${isCompleted ? 'bg-green-600 text-white' : 'bg-dark-700 text-gray-200 hover:bg-dark-600'}`}
              disabled={isCompleted || isLoadingPlan || !currentPlanId}
            >
              {isCompleted ? 'Da hoan thanh ngay' : 'Danh dau hoan thanh ngay'}
            </button>
            <button onClick={() => navigateDate(-1)} className="p-2 hover:bg-dark-700 rounded-lg" aria-label="Ngay truoc">
              <ChevronLeft size={16} />
            </button>
            <button
              onClick={() => setSelectedDate(new Date())}
              className="px-3 py-2 rounded-lg bg-dark-700 text-sm text-gray-200 hover:bg-dark-600"
            >
              Hôm nay
            </button>
            <button onClick={() => navigateDate(1)} className="p-2 hover:bg-dark-700 rounded-lg" aria-label="Ngay sau">
              <ChevronRight size={16} />
            </button>
          </div>
        </div>

        {planError && (
          <div className="mb-6 rounded-xl border border-red-500/30 bg-red-500/10 px-4 py-3 text-sm text-red-300">
            {planError}
          </div>
        )}

        <div className="grid grid-cols-1 md:grid-cols-3 gap-6 mb-8">
          <div className="md:col-span-2 bg-dark-800 rounded-2xl p-6 flex flex-col sm:flex-row items-center gap-8 relative overflow-hidden">
            <div className="relative w-32 h-32 flex-shrink-0 flex items-center justify-center">
              <div className="w-full h-full rounded-full border-[6px] border-dark-700 absolute"></div>
              <div className="w-full h-full rounded-full border-[6px] border-primary border-t-transparent border-l-transparent absolute rotate-45"></div>
              <div className="text-center z-10">
                <p className="text-xs text-gray-400">CÒN LẠI</p>
                <p className="text-3xl font-bold">{remainingCalories}</p>
                <p className="text-xs text-gray-400">kcal</p>
              </div>
            </div>

            <div className="flex-1 w-full space-y-4">
              <div>
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-blue-400 font-medium">● Carbs (Tinh bột)</span>
                  <span className="text-gray-400">{macroTotals.carbs}g / {CARB_TARGET_G}g</span>
                </div>
                <div className="h-2 w-full bg-dark-900 rounded-full">
                  <div
                    className="h-full bg-blue-500 rounded-full"
                    style={{ width: `${Math.min((macroTotals.carbs / CARB_TARGET_G) * 100, 100)}%` }}
                  ></div>
                </div>
              </div>
              <div>
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-primary font-medium">● Protein (Đạm)</span>
                  <span className="text-gray-400">{macroTotals.protein}g / {PROTEIN_TARGET_G}g</span>
                </div>
                <div className="h-2 w-full bg-dark-900 rounded-full">
                  <div
                    className="h-full bg-primary rounded-full"
                    style={{ width: `${Math.min((macroTotals.protein / PROTEIN_TARGET_G) * 100, 100)}%` }}
                  ></div>
                </div>
              </div>
              <div>
                <div className="flex justify-between text-sm mb-1">
                  <span className="text-yellow-500 font-medium">● Fat (Chất béo)</span>
                  <span className="text-gray-400">{macroTotals.fat}g / {FAT_TARGET_G}g</span>
                </div>
                <div className="h-2 w-full bg-dark-900 rounded-full">
                  <div
                    className="h-full bg-yellow-500 rounded-full"
                    style={{ width: `${Math.min((macroTotals.fat / FAT_TARGET_G) * 100, 100)}%` }}
                  ></div>
                </div>
              </div>
            </div>
          </div>

          <div className="bg-blue-600 rounded-2xl p-6 text-white relative flex flex-col justify-between overflow-hidden min-h-[200px]">
            <div className="flex justify-between items-start z-10">
              <div>
                <h3 className="font-semibold">Nước uống</h3>
                <p className="text-blue-200 text-sm">Mục tiêu: 2.5L</p>
              </div>
              <button className="p-2 bg-blue-500 rounded-lg hover:bg-blue-400">
                <Trash2 size={16} />
              </button>
            </div>

            <div className="z-10 text-center my-4">
              <span className="text-5xl font-bold">{waterIntake.toFixed(1)}</span>
              <span className="text-xl"> L</span>
            </div>

            <div className="flex justify-center gap-4 z-10">
              <button
                onClick={() => removeWater(0.25)}
                className="w-10 h-10 rounded-full bg-blue-500 flex items-center justify-center hover:bg-blue-400 disabled:opacity-50"
                disabled={waterIntake <= 0}
              >
                -
              </button>
              <button
                onClick={() => addWater(0.25)}
                className="w-10 h-10 rounded-full bg-white text-blue-600 flex items-center justify-center hover:bg-gray-100 font-bold"
              >
                +
              </button>
            </div>
            <p className="z-10 mt-4 text-center text-xs text-blue-100/80">
              Theo doi nuoc hien tai dang o che do local, khong dong bo backend.
            </p>
            <div className="absolute -bottom-10 -right-10 opacity-20">
              <Droplets size={150} />
            </div>
          </div>
        </div>

        {isLoadingPlan && (
          <div className="mb-6 rounded-xl border border-dark-700 bg-dark-800 px-4 py-3 text-sm text-gray-300">
            Dang tai du lieu bua an...
          </div>
        )}

        <div className="space-y-6">
          <MealSection
            title="Bữa sáng"
            mealType="breakfast"
            calories={`${getMealCalories('breakfast')} kcal`}
            recommended="400-600"
            items={meals.breakfast.items}
            onToggleItem={(index) => toggleMealItem('breakfast', index)}
            onAddMeal={() => openAddMealModal('breakfast')}
            onRemoveItem={(index) => handleRemoveFood('breakfast', index)}
            isBusy={isMutatingMeals}
          />

          <MealSection
            title="Bữa trưa"
            mealType="lunch"
            calories={`${getMealCalories('lunch')} kcal`}
            recommended="600-700"
            items={meals.lunch.items}
            onToggleItem={(index) => toggleMealItem('lunch', index)}
            onAddMeal={() => openAddMealModal('lunch')}
            onRemoveItem={(index) => handleRemoveFood('lunch', index)}
            isBusy={isMutatingMeals}
          />

          <MealSection
            title="Bữa tối"
            mealType="dinner"
            calories={`${getMealCalories('dinner')} kcal`}
            recommended="500-600"
            items={meals.dinner.items}
            onToggleItem={(index) => toggleMealItem('dinner', index)}
            onAddMeal={() => openAddMealModal('dinner')}
            onRemoveItem={(index) => handleRemoveFood('dinner', index)}
            isBusy={isMutatingMeals}
          />

          <MealSection
            title="Bữa phụ"
            mealType="snack"
            calories={`${getMealCalories('snack')} kcal`}
            recommended="200-300"
            items={meals.snack.items}
            onToggleItem={(index) => toggleMealItem('snack', index)}
            onAddMeal={() => openAddMealModal('snack')}
            onRemoveItem={(index) => handleRemoveFood('snack', index)}
            isBusy={isMutatingMeals}
          />
        </div>

        <FoodSearchModal
          isOpen={isModalOpen}
          onClose={() => setIsModalOpen(false)}
          mealType={selectedMealType}
          onAddFood={handleAddFood}
        />
      </div>
    </PageTransition>
  );
};

const MealSection = ({ title, calories, recommended, items = [], onToggleItem, onAddMeal, onRemoveItem, isBusy }) => (
  <div className="bg-dark-800 rounded-2xl p-6 border border-dark-700/50">
    <div className="flex justify-between items-center mb-6">
      <div className="flex items-center gap-3">
        <div
          className={`p-2 rounded-full ${title.includes('sáng') ? 'bg-orange-500/20 text-orange-500' : title.includes('trưa') ? 'bg-yellow-500/20 text-yellow-500' : title.includes('phụ') ? 'bg-blue-500/20 text-blue-500' : 'bg-purple-500/20 text-purple-500'}`}
        >
          <div className="w-2 h-2 rounded-full bg-current"></div>
        </div>
        <div>
          <h3 className="font-bold text-lg">{title}</h3>
          <p className="text-gray-400 text-sm">{calories} • Khuyến nghị: {recommended}</p>
        </div>
      </div>
      <button onClick={onAddMeal} className="flex items-center gap-1 text-primary hover:text-green-400 font-medium text-sm" disabled={isBusy}>
        <Plus size={16} /> Thêm món
      </button>
    </div>

    {items.length === 0 ? (
      <div
        onClick={onAddMeal}
        className="border-2 border-dashed border-dark-700 rounded-xl p-8 flex flex-col items-center justify-center text-gray-500 gap-2 hover:border-gray-600 cursor-pointer transition-colors"
      >
        <div className="p-3 bg-dark-700 rounded-full mb-2">
          <Plus size={24} />
        </div>
        <p>Chưa có món ăn nào</p>
        <p className="text-primary text-sm flex items-center gap-1">✨ Thêm món mới</p>
      </div>
    ) : (
      <div className="space-y-4">
        {items.map((item, idx) => (
          <div
            key={item.logId || idx}
            className={`flex justify-between items-center bg-dark-900/50 p-4 rounded-xl hover:bg-dark-900 transition-colors cursor-pointer group ${item.completed ? 'border border-green-500/20' : ''}`}
          >
            <div className="flex items-center gap-4">
              <img src={item.img} alt={item.name} className="w-16 h-16 rounded-xl object-cover" />
              <div className="flex-1">
                <div className="flex items-center gap-2 mb-1">
                  <h4 className={`font-bold text-lg ${item.completed ? 'line-through text-gray-500' : ''}`}>{item.name}</h4>
                  {item.completed && <CheckCircle size={16} className="text-green-500" />}
                </div>
                <p className={`text-gray-500 text-sm mb-2 ${item.completed ? 'line-through' : ''}`}>{item.sub}</p>
                <div className="flex gap-2">
                  {item.carb && <span className="text-[10px] font-bold bg-blue-500/10 text-blue-400 px-2 py-1 rounded">{item.carb}</span>}
                  {item.protein && <span className="text-[10px] font-bold bg-green-500/10 text-green-400 px-2 py-1 rounded">{item.protein}</span>}
                  {item.fat && <span className="text-[10px] font-bold bg-yellow-500/10 text-yellow-400 px-2 py-1 rounded">{item.fat}</span>}
                </div>
              </div>
            </div>
            <div className="flex items-center gap-3">
              <span className={`font-bold ${item.completed ? 'text-gray-500 line-through' : 'text-green-400'}`}>{item.cal} kcal</span>
              <button
                onClick={() => onRemoveItem(idx)}
                className="p-2 rounded-lg bg-red-500/10 text-red-500 hover:bg-red-500/20 opacity-0 group-hover:opacity-100 transition-all disabled:opacity-40"
                title="Xóa món"
                disabled={isBusy}
              >
                <Trash2 size={16} />
              </button>
              <button
                onClick={() => onToggleItem(idx)}
                className={`p-2 rounded-lg transition-colors ${
                  item.completed
                    ? 'bg-green-500/20 text-green-500 hover:bg-green-500/30'
                    : 'bg-gray-700 text-gray-400 hover:bg-gray-600'
                }`}
              >
                {item.completed ? <CheckCircle size={16} /> : <Clock size={16} />}
              </button>
            </div>
          </div>
        ))}
      </div>
    )}
  </div>
);

export default PlanPage;
