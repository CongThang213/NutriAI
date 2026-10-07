import React, { useState, useEffect, useMemo, useCallback } from 'react';
import {
  ShoppingCart,
  CheckCircle2,
  Circle,
  Copy,
  RotateCcw,
  RefreshCw,
  Search,
  Filter,
  Calendar,
  ChevronRight,
  ExternalLink,
  AlertCircle,
  Layers,
  Sparkles,
  ShoppingBag,
  Check,
} from 'lucide-react';
import { Link, useSearchParams } from 'react-router-dom';
import {
  getActiveMealPlanApi,
  getAllMealPlansApi,
  getMealPlanShoppingListApi,
} from '../api/mealPlanApi';
import { getApiErrorMessage } from '../api/httpClient';

const CATEGORY_ICONS = {
  'Rau củ': '🥦',
  'Thịt & Trứng': '🥩',
  'Thủy hải sản': '🐟',
  'Ngũ cốc & Tinh bột': '🌾',
  'Trái cây': '🍎',
  'Sữa & Chế phẩm': '🥛',
  'Gia vị & Nước sốt': '🧂',
  'Khác': '📦',
};

const formatDateDisplay = (dateStr) => {
  if (!dateStr) return '';
  try {
    const [y, m, d] = dateStr.split('-');
    return `${d}/${m}/${y}`;
  } catch {
    return dateStr;
  }
};

const ShoppingListPage = () => {
  const [searchParams, setSearchParams] = useSearchParams();
  const planIdParam = searchParams.get('plan_id');

  // Plan Selection States
  const [plans, setPlans] = useState([]);
  const [selectedPlanId, setSelectedPlanId] = useState(planIdParam || '');
  const [selectedPlanInfo, setSelectedPlanInfo] = useState(null);

  // Shopping List Data States
  const [shoppingData, setShoppingData] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [errorMessage, setErrorMessage] = useState(null);

  // Filter & Search States
  const [searchTerm, setSearchTerm] = useState('');
  const [filterMode, setFilterMode] = useState('all'); // 'all' | 'pending' | 'purchased'

  // Checked state stored per plan_id in localStorage
  const [checkedItems, setCheckedItems] = useState({});
  const [copyToast, setCopyToast] = useState(false);

  // 1. Fetch available plans on mount
  useEffect(() => {
    let isMounted = true;
    const fetchPlans = async () => {
      try {
        const [activePlan, allPlans] = await Promise.all([
          getActiveMealPlanApi().catch(() => null),
          getAllMealPlansApi().catch(() => []),
        ]);

        if (!isMounted) return;

        const planList = Array.isArray(allPlans) ? allPlans : [];
        setPlans(planList);

        // Determine which plan to show:
        // Priority: URL plan_id -> Active plan -> First available plan
        if (planIdParam) {
          setSelectedPlanId(planIdParam);
        } else if (activePlan?.plan_id) {
          setSelectedPlanId(activePlan.plan_id);
          setSelectedPlanInfo(activePlan);
        } else if (planList.length > 0) {
          setSelectedPlanId(planList[0].plan_id);
          setSelectedPlanInfo(planList[0]);
        }
      } catch (err) {
        if (isMounted) {
          setErrorMessage(getApiErrorMessage(err, 'Không thể tải danh sách kế hoạch'));
        }
      }
    };

    fetchPlans();
    return () => {
      isMounted = false;
    };
  }, [planIdParam]);

  // 2. Load checked items from localStorage when selectedPlanId changes
  useEffect(() => {
    if (!selectedPlanId) return;
    try {
      const stored = localStorage.getItem(`nutriai_shopping_checked_${selectedPlanId}`);
      if (stored) {
        setCheckedItems(JSON.parse(stored));
      } else {
        setCheckedItems({});
      }
    } catch {
      setCheckedItems({});
    }
  }, [selectedPlanId]);

  // 3. Save checked items to localStorage
  const saveCheckedState = useCallback((newChecked) => {
    setCheckedItems(newChecked);
    if (selectedPlanId) {
      try {
        localStorage.setItem(`nutriai_shopping_checked_${selectedPlanId}`, JSON.stringify(newChecked));
      } catch {
        // localStorage full or disabled
      }
    }
  }, [selectedPlanId]);

  // 4. Fetch shopping list for selected plan
  const fetchShoppingList = useCallback(async (planId, isRefresh = false) => {
    if (!planId) {
      setIsLoading(false);
      return;
    }

    if (isRefresh) {
      setIsRefreshing(true);
    } else {
      setIsLoading(true);
    }
    setErrorMessage(null);

    try {
      const data = await getMealPlanShoppingListApi(planId);
      setShoppingData(data);
    } catch (err) {
      setErrorMessage(getApiErrorMessage(err, 'Không thể tải danh sách mua sắm'));
    } finally {
      setIsLoading(false);
      setIsRefreshing(false);
    }
  }, []);

  useEffect(() => {
    if (selectedPlanId) {
      fetchShoppingList(selectedPlanId);
      // update plan info
      const found = plans.find((p) => p.plan_id === selectedPlanId);
      if (found) setSelectedPlanInfo(found);
    }
  }, [selectedPlanId, fetchShoppingList, plans]);

  // Toggle item checked state
  const handleToggleItem = (itemKey) => {
    const next = { ...checkedItems, [itemKey]: !checkedItems[itemKey] };
    saveCheckedState(next);
  };

  // Reset all checked items
  const handleResetChecked = () => {
    if (window.confirm('Bạn có muốn đặt lại tất cả các món đã mua thành chưa mua?')) {
      saveCheckedState({});
    }
  };

  // Copy shopping list as formatted text to clipboard
  const handleCopyClipboard = () => {
    if (!shoppingData?.shopping_list) return;

    let text = `🛒 DANH SÁCH MUA SẮM NUTRI-AI\n`;
    if (shoppingData.plan_name) {
      text += `Kế hoạch: ${shoppingData.plan_name}\n`;
      text += `Thời gian: ${formatDateDisplay(shoppingData.start_date)} - ${formatDateDisplay(shoppingData.end_date)}\n\n`;
    }

    Object.entries(shoppingData.shopping_list).forEach(([category, items]) => {
      if (!items || items.length === 0) return;
      text += `📁 ${category.toUpperCase()}:\n`;
      items.forEach((item) => {
        const isDone = !!checkedItems[item.item_key];
        const mark = isDone ? '[x]' : '[ ]';
        text += `  ${mark} ${item.name}: ${item.quantity} ${item.unit}`;
        if (item.recipes && item.recipes.length > 0) {
          text += ` (${item.recipes.join(', ')})`;
        }
        text += `\n`;
      });
      text += `\n`;
    });

    navigator.clipboard.writeText(text);
    setCopyToast(true);
    setTimeout(() => setCopyToast(false), 3000);
  };

  // Compute stats and filtered categories
  const { allItemsList, totalCount, purchasedCount, pendingCount, completionPercent, filteredCategories } = useMemo(() => {
    if (!shoppingData?.shopping_list) {
      return {
        allItemsList: [],
        totalCount: 0,
        purchasedCount: 0,
        pendingCount: 0,
        completionPercent: 0,
        filteredCategories: {},
      };
    }

    const allItems = [];
    const filtered = {};

    Object.entries(shoppingData.shopping_list).forEach(([category, items]) => {
      const catFiltered = [];
      items.forEach((item) => {
        allItems.push(item);
        const isPurchased = !!checkedItems[item.item_key];

        // Search match
        const matchesSearch = !searchTerm.trim() || item.name.toLowerCase().includes(searchTerm.trim().toLowerCase());

        // Filter mode match
        let matchesFilter = true;
        if (filterMode === 'pending') matchesFilter = !isPurchased;
        if (filterMode === 'purchased') matchesFilter = isPurchased;

        if (matchesSearch && matchesFilter) {
          catFiltered.push(item);
        }
      });

      if (catFiltered.length > 0) {
        filtered[category] = catFiltered;
      }
    });

    const total = allItems.length;
    const purchased = allItems.filter((i) => !!checkedItems[i.item_key]).length;
    const pending = total - purchased;
    const percent = total > 0 ? Math.round((purchased / total) * 100) : 0;

    return {
      allItemsList: allItems,
      totalCount: total,
      purchasedCount: purchased,
      pendingCount: pending,
      completionPercent: percent,
      filteredCategories: filtered,
    };
  }, [shoppingData, checkedItems, searchTerm, filterMode]);

  return (
    <div className="max-w-6xl mx-auto space-y-8 animate-in fade-in duration-300">
      {/* Toast Notification */}
      {copyToast && (
        <div className="fixed bottom-6 right-6 z-50 bg-emerald-600 text-white px-4 py-3 rounded-2xl shadow-xl shadow-emerald-900/40 flex items-center gap-2.5 animate-in slide-in-from-bottom-5">
          <Check className="w-5 h-5 text-white" />
          <span className="text-sm font-medium">Đã sao chép danh sách mua sắm vào bộ nhớ tạm!</span>
        </div>
      )}

      {/* Header Section */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-gray-800/80 pb-6">
        <div>
          <div className="flex items-center gap-3 mb-2">
            <div className="w-10 h-10 rounded-2xl bg-gradient-to-tr from-emerald-500 to-teal-400 flex items-center justify-center text-white shadow-lg shadow-emerald-500/20">
              <ShoppingCart className="w-5 h-5" />
            </div>
            <div>
              <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-white">
                Danh sách Mua sắm (Shopping List)
              </h1>
              <p className="text-sm text-gray-400">
                Tự động tổng hợp và nhóm nguyên liệu cần mua từ Kế hoạch dinh dưỡng
              </p>
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="flex flex-wrap items-center gap-2.5">
          <button
            onClick={() => fetchShoppingList(selectedPlanId, true)}
            disabled={isRefreshing || !selectedPlanId}
            className="px-3.5 py-2 bg-[#141c24] hover:bg-gray-800 border border-gray-800 rounded-xl text-xs font-medium text-gray-300 hover:text-white flex items-center gap-2 transition-colors disabled:opacity-50"
            title="Làm mới dữ liệu từ kế hoạch"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isRefreshing ? 'animate-spin text-emerald-400' : ''}`} />
            <span>Làm mới</span>
          </button>

          <button
            onClick={handleResetChecked}
            disabled={purchasedCount === 0}
            className="px-3.5 py-2 bg-[#141c24] hover:bg-gray-800 border border-gray-800 rounded-xl text-xs font-medium text-gray-300 hover:text-amber-400 flex items-center gap-2 transition-colors disabled:opacity-40"
            title="Đặt lại toàn bộ trạng thái đánh dấu đã mua"
          >
            <RotateCcw className="w-3.5 h-3.5" />
            <span>Bỏ chọn tất cả</span>
          </button>

          <button
            onClick={handleCopyClipboard}
            disabled={totalCount === 0}
            className="px-4 py-2 bg-gradient-to-r from-emerald-500 to-teal-600 hover:from-emerald-600 hover:to-teal-700 text-white rounded-xl text-xs font-semibold flex items-center gap-2 shadow-md shadow-emerald-500/20 transition-all disabled:opacity-40"
          >
            <Copy className="w-3.5 h-3.5" />
            <span>Sao chép danh sách</span>
          </button>
        </div>
      </div>

      {/* Plan Selector Bar */}
      <div className="bg-[#141c24]/90 border border-gray-800/80 rounded-2xl p-4 sm:p-5 flex flex-col md:flex-row md:items-center justify-between gap-4 shadow-sm">
        <div className="flex items-center gap-3">
          <Calendar className="w-5 h-5 text-emerald-400 shrink-0" />
          <div className="flex-1">
            <label className="text-[11px] font-semibold tracking-wider uppercase text-gray-400 block mb-1">
              Chọn Kế hoạch Dinh dưỡng
            </label>
            <div className="flex items-center gap-3">
              <select
                value={selectedPlanId}
                onChange={(e) => {
                  setSelectedPlanId(e.target.value);
                  setSearchParams({ plan_id: e.target.value });
                }}
                className="bg-[#0b1116] border border-gray-700/80 rounded-xl px-3 py-1.5 text-sm font-medium text-white focus:outline-none focus:border-emerald-500 transition-colors cursor-pointer"
              >
                {plans.map((p) => (
                  <option key={p.plan_id} value={p.plan_id}>
                    {p.is_active ? '⭐ [Đang áp dụng] ' : ''}
                    {p.plan_name} ({formatDateDisplay(p.start_date)} - {formatDateDisplay(p.end_date)})
                  </option>
                ))}
                {plans.length === 0 && <option value="">Chưa có kế hoạch nào</option>}
              </select>

              {selectedPlanInfo && (
                <span
                  className={`text-[11px] font-semibold px-2.5 py-0.5 rounded-full border ${
                    selectedPlanInfo.is_active
                      ? 'bg-emerald-500/10 border-emerald-500/30 text-emerald-400'
                      : 'bg-gray-800 border-gray-700 text-gray-400'
                  }`}
                >
                  {selectedPlanInfo.is_active ? 'Đang áp dụng' : 'Lưu trữ'}
                </span>
              )}
            </div>
          </div>
        </div>

        <Link
          to="/plan"
          className="text-xs text-emerald-400 hover:text-emerald-300 font-medium flex items-center gap-1 self-start md:self-center group"
        >
          <span>Quản lý Kế hoạch</span>
          <ExternalLink className="w-3.5 h-3.5 group-hover:translate-x-0.5 transition-transform" />
        </Link>
      </div>

      {/* Stats Summary Cards */}
      {selectedPlanId && totalCount > 0 && (
        <div className="grid grid-cols-2 lg:grid-cols-4 gap-3 sm:gap-4">
          {/* Card 1: Total */}
          <div className="bg-[#141c24]/80 border border-gray-800/80 rounded-2xl p-4">
            <div className="flex items-center justify-between text-gray-400 mb-2">
              <span className="text-xs font-medium">Tổng nguyên liệu</span>
              <Layers className="w-4 h-4 text-emerald-400" />
            </div>
            <div className="flex items-baseline gap-2">
              <span className="text-2xl sm:text-3xl font-bold text-white">{totalCount}</span>
              <span className="text-xs text-gray-400">món</span>
            </div>
          </div>

          {/* Card 2: Purchased */}
          <div className="bg-[#141c24]/80 border border-gray-800/80 rounded-2xl p-4">
            <div className="flex items-center justify-between text-gray-400 mb-2">
              <span className="text-xs font-medium">Đã mua</span>
              <CheckCircle2 className="w-4 h-4 text-teal-400" />
            </div>
            <div className="flex items-baseline gap-2">
              <span className="text-2xl sm:text-3xl font-bold text-teal-400">{purchasedCount}</span>
              <span className="text-xs text-gray-400">món</span>
            </div>
          </div>

          {/* Card 3: Pending */}
          <div className="bg-[#141c24]/80 border border-gray-800/80 rounded-2xl p-4">
            <div className="flex items-center justify-between text-gray-400 mb-2">
              <span className="text-xs font-medium">Cần mua thêm</span>
              <ShoppingBag className="w-4 h-4 text-amber-400" />
            </div>
            <div className="flex items-baseline gap-2">
              <span className="text-2xl sm:text-3xl font-bold text-amber-400">{pendingCount}</span>
              <span className="text-xs text-gray-400">món</span>
            </div>
          </div>

          {/* Card 4: Progress */}
          <div className="bg-[#141c24]/80 border border-gray-800/80 rounded-2xl p-4 flex flex-col justify-between">
            <div className="flex items-center justify-between text-gray-400 mb-2">
              <span className="text-xs font-medium">Tiến độ mua sắm</span>
              <span className="text-xs font-bold text-emerald-400">{completionPercent}%</span>
            </div>
            <div className="w-full bg-gray-800 rounded-full h-2.5 overflow-hidden">
              <div
                className="bg-gradient-to-r from-emerald-500 to-teal-400 h-2.5 rounded-full transition-all duration-500"
                style={{ width: `${completionPercent}%` }}
              />
            </div>
          </div>
        </div>
      )}

      {/* Filter and Search Controls */}
      {selectedPlanId && totalCount > 0 && (
        <div className="flex flex-col sm:flex-row items-center justify-between gap-3 bg-[#141c24]/50 p-2.5 rounded-2xl border border-gray-800/60">
          {/* Search */}
          <div className="relative w-full sm:w-72">
            <Search className="w-4 h-4 text-gray-400 absolute left-3.5 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Tìm nhanh nguyên liệu..."
              className="w-full bg-[#0b1116] border border-gray-700/70 rounded-xl pl-9 pr-3.5 py-1.5 text-xs text-white placeholder-gray-500 focus:outline-none focus:border-emerald-500"
            />
          </div>

          {/* Filter Pills */}
          <div className="flex items-center gap-1.5 w-full sm:w-auto">
            <button
              onClick={() => setFilterMode('all')}
              className={`px-3 py-1.5 rounded-xl text-xs font-medium transition-colors ${
                filterMode === 'all'
                  ? 'bg-emerald-500/20 text-emerald-400 border border-emerald-500/30 font-semibold'
                  : 'text-gray-400 hover:text-white bg-[#0b1116]'
              }`}
            >
              Tất cả ({totalCount})
            </button>
            <button
              onClick={() => setFilterMode('pending')}
              className={`px-3 py-1.5 rounded-xl text-xs font-medium transition-colors ${
                filterMode === 'pending'
                  ? 'bg-amber-500/20 text-amber-400 border border-amber-500/30 font-semibold'
                  : 'text-gray-400 hover:text-white bg-[#0b1116]'
              }`}
            >
              Cần mua ({pendingCount})
            </button>
            <button
              onClick={() => setFilterMode('purchased')}
              className={`px-3 py-1.5 rounded-xl text-xs font-medium transition-colors ${
                filterMode === 'purchased'
                  ? 'bg-teal-500/20 text-teal-400 border border-teal-500/30 font-semibold'
                  : 'text-gray-400 hover:text-white bg-[#0b1116]'
              }`}
            >
              Đã mua ({purchasedCount})
            </button>
          </div>
        </div>
      )}

      {/* Loading State */}
      {isLoading && (
        <div className="py-20 flex flex-col items-center justify-center text-center">
          <div className="w-10 h-10 border-2 border-emerald-500 border-t-transparent rounded-full animate-spin mb-4" />
          <p className="text-sm text-gray-400">Đang tổng hợp danh sách nguyên liệu từ kế hoạch...</p>
        </div>
      )}

      {/* Error State */}
      {errorMessage && (
        <div className="bg-red-500/10 border border-red-500/30 rounded-2xl p-6 text-center text-red-400 max-w-lg mx-auto">
          <AlertCircle className="w-8 h-8 mx-auto mb-2" />
          <p className="text-sm font-semibold">{errorMessage}</p>
        </div>
      )}

      {/* Empty States */}
      {!isLoading && !errorMessage && plans.length === 0 && (
        <div className="bg-[#141c24]/50 border border-gray-800 rounded-2xl p-12 text-center max-w-md mx-auto">
          <ShoppingBag className="w-12 h-12 text-gray-600 mx-auto mb-4" />
          <h3 className="text-lg font-bold text-white mb-2">Chưa có kế hoạch dinh dưỡng nào</h3>
          <p className="text-xs text-gray-400 mb-6">
            Hãy tạo kế hoạch thực đơn đầu tiên để NutriAI tự động tính toán danh sách đi chợ cho bạn.
          </p>
          <Link
            to="/plan"
            className="inline-flex items-center gap-2 px-5 py-2.5 bg-emerald-500 hover:bg-emerald-600 text-white rounded-xl text-xs font-semibold shadow-lg shadow-emerald-500/20"
          >
            <Sparkles className="w-4 h-4" />
            <span>Tạo kế hoạch dinh dưỡng ngay</span>
          </Link>
        </div>
      )}

      {!isLoading && !errorMessage && selectedPlanId && totalCount === 0 && (
        <div className="bg-[#141c24]/50 border border-gray-800 rounded-2xl p-12 text-center max-w-md mx-auto">
          <ShoppingBag className="w-12 h-12 text-gray-600 mx-auto mb-4" />
          <h3 className="text-lg font-bold text-white mb-2">Kế hoạch này chưa có món ăn nào</h3>
          <p className="text-xs text-gray-400 mb-6">
            Thêm các món ăn hoặc công thức vào kế hoạch để tự động sinh danh sách nguyên liệu cần mua.
          </p>
          <Link
            to="/plan"
            className="inline-flex items-center gap-2 px-5 py-2.5 bg-emerald-500 hover:bg-emerald-600 text-white rounded-xl text-xs font-semibold"
          >
            <span>Đến trang Kế hoạch để thêm món</span>
            <ChevronRight className="w-4 h-4" />
          </Link>
        </div>
      )}

      {/* Main Grouped Shopping List */}
      {!isLoading && !errorMessage && totalCount > 0 && Object.keys(filteredCategories).length === 0 && (
        <div className="py-12 text-center text-gray-500 text-sm">
          Không có nguyên liệu nào khớp với bộ lọc hoặc từ khóa tìm kiếm.
        </div>
      )}

      {!isLoading && !errorMessage && Object.keys(filteredCategories).length > 0 && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
          {Object.entries(filteredCategories).map(([category, items]) => {
            const icon = CATEGORY_ICONS[category] || '📦';
            const catPurchased = items.filter((i) => !!checkedItems[i.item_key]).length;

            return (
              <div
                key={category}
                className="bg-[#141c24]/90 border border-gray-800/80 rounded-2xl p-5 shadow-sm hover:border-gray-700/70 transition-all flex flex-col justify-between"
              >
                <div>
                  {/* Category Header */}
                  <div className="flex items-center justify-between pb-3.5 mb-3.5 border-b border-gray-800/80">
                    <div className="flex items-center gap-2.5">
                      <span className="text-xl" role="img" aria-label={category}>
                        {icon}
                      </span>
                      <h3 className="text-base font-bold text-white tracking-tight">{category}</h3>
                    </div>
                    <span className="text-[11px] font-semibold text-gray-400 bg-[#0b1116] px-2.5 py-1 rounded-lg border border-gray-800">
                      {catPurchased}/{items.length} đã mua
                    </span>
                  </div>

                  {/* Items list */}
                  <div className="space-y-2">
                    {items.map((item) => {
                      const isChecked = !!checkedItems[item.item_key];

                      return (
                        <div
                          key={item.item_key}
                          onClick={() => handleToggleItem(item.item_key)}
                          className={`p-3 rounded-xl border transition-all cursor-pointer select-none flex items-start justify-between gap-3 ${
                            isChecked
                              ? 'bg-[#0b1116]/60 border-gray-800/60 opacity-60'
                              : 'bg-[#0b1116] border-gray-700/60 hover:border-emerald-500/50 hover:bg-[#0e161d]'
                          }`}
                        >
                          <div className="flex items-start gap-3 flex-1 min-w-0">
                            {/* Checkbox Icon */}
                            <div className="mt-0.5 shrink-0">
                              {isChecked ? (
                                <CheckCircle2 className="w-5 h-5 text-teal-400" />
                              ) : (
                                <Circle className="w-5 h-5 text-gray-500 hover:text-emerald-400 transition-colors" />
                              )}
                            </div>

                            {/* Name & Recipe Source Tags */}
                            <div className="min-w-0 flex-1">
                              <p
                                className={`text-sm font-semibold truncate ${
                                  isChecked ? 'line-through text-gray-500' : 'text-gray-200'
                                }`}
                              >
                                {item.name}
                              </p>
                              {item.recipes && item.recipes.length > 0 && (
                                <p className="text-[11px] text-gray-500 truncate mt-0.5">
                                  Dùng cho: {item.recipes.join(', ')}
                                </p>
                              )}
                            </div>
                          </div>

                          {/* Quantity Badge */}
                          <div className="shrink-0 text-right">
                            <span
                              className={`text-xs font-bold px-2.5 py-1 rounded-lg ${
                                isChecked
                                  ? 'bg-gray-800/60 text-gray-500'
                                  : 'bg-emerald-500/15 border border-emerald-500/25 text-emerald-400'
                              }`}
                            >
                              {item.quantity} {item.unit}
                            </span>
                          </div>
                        </div>
                      );
                    })}
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
};

export default ShoppingListPage;
