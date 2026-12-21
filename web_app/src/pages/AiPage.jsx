import React, { useState, useEffect, useRef } from 'react';
import { Link } from 'react-router-dom';
import {
  Sparkles,
  Camera,
  Search,
  Bot,
  Upload,
  RefreshCw,
  AlertCircle,
  AlertTriangle,
  CheckCircle,
  Flame,
  Scale,
  ArrowRight,
  Info,
  X,
  FileImage,
  Layers,
} from 'lucide-react';
import PageTransition from '../components/PageTransition';
import {
  analyzeFoodVisionApi,
  calculateVisionNutritionApi,
  searchNutritionAiApi,
  calculateNutritionAiApi,
  getAiErrorMessage,
} from '../api/aiApi';

const MAX_IMAGE_SIZE_BYTES = 10 * 1024 * 1024; // 10MB
const ALLOWED_IMAGE_TYPES = ['image/jpeg', 'image/jpg', 'image/png', 'image/webp'];

const QUANTITY_OPTIONS = [0.5, 1, 1.5, 2];

const AiPage = () => {
  const [activeTab, setActiveTab] = useState('vision'); // 'vision' | 'search'

  // ==========================================
  // TAB 1: VISION STATE
  // ==========================================
  const [selectedFile, setSelectedFile] = useState(null);
  const [previewUrl, setPreviewUrl] = useState(null);
  const [userHint, setUserHint] = useState('');
  const [fileValidationError, setFileValidationError] = useState(null);

  const [isAnalyzing, setIsAnalyzing] = useState(false);
  const [analyzeError, setAnalyzeError] = useState(null);
  const [visionResult, setVisionResult] = useState(null);

  // Vision portion calculation state
  const [selectedPresetId, setSelectedPresetId] = useState(null);
  const [isCustomGrams, setIsCustomGrams] = useState(false);
  const [customGrams, setCustomGrams] = useState('');
  const [quantity, setQuantity] = useState(1);
  const [isCalculatingVision, setIsCalculatingVision] = useState(false);
  const [calculatedVisionNutrition, setCalculatedVisionNutrition] = useState(null);
  const [visionCalcError, setVisionCalcError] = useState(null);

  const fileInputRef = useRef(null);

  // Clean up object URLs when preview changes or component unmounts
  useEffect(() => {
    return () => {
      if (previewUrl) {
        URL.revokeObjectURL(previewUrl);
      }
    };
  }, [previewUrl]);

  // Handle image selection
  const handleFileChange = (e) => {
    const file = e.target.files?.[0];
    if (!file) return;

    setFileValidationError(null);
    setAnalyzeError(null);
    setVisionResult(null);
    setCalculatedVisionNutrition(null);
    setVisionCalcError(null);

    // Validate type
    if (!ALLOWED_IMAGE_TYPES.includes(file.type.toLowerCase())) {
      setFileValidationError('Định dạng ảnh không hợp lệ. Vui lòng chọn ảnh JPG, PNG hoặc WEBP.');
      return;
    }

    // Validate size
    if (file.size > MAX_IMAGE_SIZE_BYTES) {
      setFileValidationError('Dung lượng ảnh vượt quá 10MB. Vui lòng chọn ảnh nhỏ hơn.');
      return;
    }

    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
    }

    const objectUrl = URL.createObjectURL(file);
    setSelectedFile(file);
    setPreviewUrl(objectUrl);
  };

  // Drag and drop handlers
  const handleDrop = (e) => {
    e.preventDefault();
    const file = e.dataTransfer.files?.[0];
    if (!file) return;

    setFileValidationError(null);
    setAnalyzeError(null);
    setVisionResult(null);
    setCalculatedVisionNutrition(null);

    if (!ALLOWED_IMAGE_TYPES.includes(file.type.toLowerCase())) {
      setFileValidationError('Định dạng ảnh không hợp lệ. Vui lòng chọn ảnh JPG, PNG hoặc WEBP.');
      return;
    }

    if (file.size > MAX_IMAGE_SIZE_BYTES) {
      setFileValidationError('Dung lượng ảnh vượt quá 10MB. Vui lòng chọn ảnh nhỏ hơn.');
      return;
    }

    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
    }

    const objectUrl = URL.createObjectURL(file);
    setSelectedFile(file);
    setPreviewUrl(objectUrl);
  };

  const handleDragOver = (e) => {
    e.preventDefault();
  };

  // Reset Vision form
  const handleResetVision = () => {
    if (previewUrl) {
      URL.revokeObjectURL(previewUrl);
    }
    setSelectedFile(null);
    setPreviewUrl(null);
    setUserHint('');
    setFileValidationError(null);
    setAnalyzeError(null);
    setVisionResult(null);
    setCalculatedVisionNutrition(null);
    setVisionCalcError(null);
    setSelectedPresetId(null);
    setIsCustomGrams(false);
    setCustomGrams('');
    setQuantity(1);
    if (fileInputRef.current) {
      fileInputRef.current.value = '';
    }
  };

  // Submit image to /vision/analyze
  const handleAnalyzeImage = async (e) => {
    e?.preventDefault();
    if (!selectedFile || isAnalyzing) return;

    setIsAnalyzing(true);
    setAnalyzeError(null);
    setVisionResult(null);
    setCalculatedVisionNutrition(null);
    setVisionCalcError(null);

    const formData = new FormData();
    formData.append('image', selectedFile);
    if (userHint.trim()) {
      formData.append('user_hint', userHint.trim());
    }

    try {
      const data = await analyzeFoodVisionApi(formData);
      setVisionResult(data);

      if (data.is_food && data.database_match) {
        // Find default preset if available
        const defaultPreset = data.portion_presets?.find((p) => p.is_default) || data.portion_presets?.[0];
        const initialPresetId = defaultPreset?.preset_id || null;
        setSelectedPresetId(initialPresetId);
        setIsCustomGrams(false);
        setCustomGrams('');
        setQuantity(1);

        // Calculate initial portion nutrition via backend
        calculateVisionNutrition(data, initialPresetId, null, 1);
      }
    } catch (err) {
      setAnalyzeError(getAiErrorMessage(err, 'Không thể phân tích hình ảnh. Vui lòng thử lại.'));
    } finally {
      setIsAnalyzing(false);
    }
  };

  // Helper to calculate nutrition for vision results
  const calculateVisionNutrition = async (vContext, presetId, pGrams, qty) => {
    if (!vContext?.database_match) return;

    setIsCalculatingVision(true);
    setVisionCalcError(null);

    const payload = {
      vision_context: vContext,
      preset_id: presetId || null,
      portion_grams: pGrams ? Number(pGrams) : null,
      quantity: Number(qty) || 1,
    };

    try {
      const calcData = await calculateVisionNutritionApi(payload);
      setCalculatedVisionNutrition(calcData);
    } catch (err) {
      setVisionCalcError(getAiErrorMessage(err, 'Không thể tính toán dinh dưỡng cho khẩu phần này.'));
    } finally {
      setIsCalculatingVision(false);
    }
  };

  // Portion preset clicked
  const handleSelectPreset = (presetId) => {
    if (isCalculatingVision || !visionResult) return;
    setSelectedPresetId(presetId);
    setIsCustomGrams(false);
    setCustomGrams('');
    calculateVisionNutrition(visionResult, presetId, null, quantity);
  };

  // Custom grams submitted
  const handleCustomGramsChange = (value) => {
    setCustomGrams(value);
  };

  const handleApplyCustomGrams = (e) => {
    e?.preventDefault();
    if (!visionResult || isCalculatingVision) return;
    const grams = parseFloat(customGrams);
    if (isNaN(grams) || grams <= 0 || grams > 5000) {
      setVisionCalcError('Khối lượng tuỳ chỉnh phải từ 1 đến 5000g');
      return;
    }
    setIsCustomGrams(true);
    setSelectedPresetId(null);
    calculateVisionNutrition(visionResult, null, grams, quantity);
  };

  // Quantity multiplier changed
  const handleQuantityChange = (newQty) => {
    if (isCalculatingVision || !visionResult) return;
    setQuantity(newQty);
    const grams = isCustomGrams && customGrams ? parseFloat(customGrams) : null;
    calculateVisionNutrition(visionResult, selectedPresetId, grams, newQty);
  };

  // ==========================================
  // TAB 2: NUTRITION SEARCH STATE
  // ==========================================
  const [searchQuery, setSearchQuery] = useState('');
  const [searchFilter, setSearchFilter] = useState('all'); // 'all' | 'recipe' | 'food'
  const [isSearching, setIsSearching] = useState(false);
  const [searchResponse, setSearchResponse] = useState(null);
  const [searchError, setSearchError] = useState(null);

  // Selected item portion calculation
  const [selectedSearchItem, setSelectedSearchItem] = useState(null);
  const [searchItemGrams, setSearchItemGrams] = useState('100');
  const [isCalculatingSearch, setIsCalculatingSearch] = useState(false);
  const [searchCalculatedNutrition, setSearchCalculatedNutrition] = useState(null);
  const [searchCalcError, setSearchCalcError] = useState(null);

  const filterMap = {
    all: ['food', 'recipe'],
    recipe: ['recipe'],
    food: ['food'],
  };

  // Trigger search
  const handleSearchSubmit = async (e) => {
    e?.preventDefault();
    const query = searchQuery.trim();
    if (!query || isSearching) return;

    setIsSearching(true);
    setSearchError(null);
    setSearchResponse(null);
    setSelectedSearchItem(null);
    setSearchCalculatedNutrition(null);

    const payload = {
      query,
      return_top_k: true,
      limit: 5,
      threshold: 70,
      item_types: filterMap[searchFilter] || ['food', 'recipe'],
    };

    try {
      const data = await searchNutritionAiApi(payload);
      setSearchResponse(data);
    } catch (err) {
      setSearchError(getAiErrorMessage(err, 'Không thể tìm kiếm dinh dưỡng. Vui lòng thử lại.'));
    } finally {
      setIsSearching(false);
    }
  };

  // Select an item from search candidates to calculate portion
  const handleSelectItemForCalc = (candidate) => {
    setSelectedSearchItem(candidate);
    setSearchCalcError(null);

    // Initial grams default: 100g for foods, default_portion_grams for recipes if present, or 400g
    let initialGrams = 100;
    if (candidate.item_type === 'recipe') {
      initialGrams = candidate.item?.default_portion_grams || 400;
    }
    setSearchItemGrams(String(initialGrams));

    calculateSearchItemNutrition(candidate, initialGrams);
  };

  // Calculate nutrition for selected candidate
  const calculateSearchItemNutrition = async (candidate, grams) => {
    if (!candidate || isCalculatingSearch) return;

    const g = parseFloat(grams);
    if (isNaN(g) || g <= 0 || g > 5000) {
      setSearchCalcError('Khối lượng phải từ 1 đến 5000g');
      return;
    }

    setIsCalculatingSearch(true);
    setSearchCalcError(null);

    const payload = {
      item_id: candidate.item_id || candidate.item?.recipe_id || candidate.item?.food_id,
      item_type: candidate.item_type,
      portion_grams: g,
    };

    try {
      const data = await calculateNutritionAiApi(payload);
      setSearchCalculatedNutrition(data);
    } catch (err) {
      setSearchCalcError(getAiErrorMessage(err, 'Không thể tính toán khẩu phần.'));
    } finally {
      setIsCalculatingSearch(false);
    }
  };

  const handleApplySearchCalcGrams = (e) => {
    e?.preventDefault();
    if (!selectedSearchItem) return;
    calculateSearchItemNutrition(selectedSearchItem, searchItemGrams);
  };

  // Macro distribution calculation helper
  const renderMacroBar = (nutr) => {
    if (!nutr) return null;
    const protein = Number(nutr.protein_g || 0);
    const carbs = Number(nutr.carbs_g || 0);
    const fat = Number(nutr.fat_g || 0);

    const totalCals = (protein * 4) + (carbs * 4) + (fat * 9);
    if (totalCals <= 0) return null;

    const pPct = Math.round(((protein * 4) / totalCals) * 100);
    const cPct = Math.round(((carbs * 4) / totalCals) * 100);
    const fPct = Math.max(0, 100 - pPct - cPct);

    return (
      <div className="space-y-1.5 pt-3 border-t border-slate-200">
        <div className="flex items-center justify-between text-[11px] text-slate-500">
          <span>Tỷ lệ phân bổ năng lượng:</span>
          <span className="font-semibold text-slate-600">
            Đạm: {pPct}% • Carbs: {cPct}% • Béo: {fPct}%
          </span>
        </div>
        <div className="w-full h-2 rounded-full overflow-hidden bg-slate-100 flex">
          <div className="bg-emerald-500 h-full transition-all duration-300" style={{ width: `${pPct}%` }} title={`Đạm: ${pPct}%`} />
          <div className="bg-blue-500 h-full transition-all duration-300" style={{ width: `${cPct}%` }} title={`Carbs: ${cPct}%`} />
          <div className="bg-purple-500 h-full transition-all duration-300" style={{ width: `${fPct}%` }} title={`Chất béo: ${fPct}%`} />
        </div>
      </div>
    );
  };

  return (
    <PageTransition>
      <div className="space-y-8 animate-fadeIn max-w-6xl mx-auto pb-12">
        {/* Header Banner */}
        <div className="p-6 sm:p-8 bg-white/90 border border-slate-200/90 rounded-3xl backdrop-blur-sm shadow-xl">
          <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-6">
            <div className="space-y-2">
              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-emerald-500/10 text-emerald-600 border border-emerald-500/20">
                <Sparkles size={14} />
                <span>Trí tuệ Nhân tạo NutriAI</span>
              </div>
              <h1 className="text-2xl sm:text-3xl font-bold text-slate-800 tracking-tight">
                Nhận diện &amp; Tra cứu Dinh dưỡng
              </h1>
              <p className="text-sm text-slate-500 max-w-2xl leading-relaxed">
                Sử dụng Gemini Vision để nhận diện món ăn từ ảnh và tính toán calo chuẩn xác theo khẩu phần thực tế.
              </p>
            </div>

            {/* Segmented Tab Switcher */}
            <div className="flex items-center p-1 bg-cream border border-slate-200 rounded-2xl self-start md:self-center">
              <button
                type="button"
                onClick={() => setActiveTab('vision')}
                className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold transition-all ${
                  activeTab === 'vision'
                    ? 'bg-emerald-500 text-white shadow-md shadow-emerald-500/20'
                    : 'text-slate-500 hover:text-slate-900'
                }`}
              >
                <Camera size={14} />
                <span>Nhận diện ảnh</span>
              </button>

              <button
                type="button"
                onClick={() => setActiveTab('search')}
                className={`flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold transition-all ${
                  activeTab === 'search'
                    ? 'bg-emerald-500 text-white shadow-md shadow-emerald-500/20'
                    : 'text-slate-500 hover:text-slate-900'
                }`}
              >
                <Search size={14} />
                <span>Tra cứu &amp; Tính toán</span>
              </button>

              <Link
                to="/chat"
                className="flex items-center gap-2 px-4 py-2 rounded-xl text-xs font-bold text-slate-500 hover:text-emerald-600 transition-all hover:bg-emerald-500/10"
              >
                <Bot size={14} />
                <span>Trợ lý Chat &amp; RAG</span>
              </Link>
            </div>
          </div>
        </div>

        {/* ========================================================= */}
        {/* TAB 1: VISION FOOD RECOGNITION */}
        {/* ========================================================= */}
        {activeTab === 'vision' && (
          <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
            {/* Left Column: Image Upload & Preview Controls */}
            <div className="lg:col-span-5 space-y-6">
              <div className="p-6 bg-white border border-slate-200 rounded-3xl space-y-5 shadow-xl">
                <div className="flex items-center justify-between pb-3 border-b border-slate-200">
                  <h2 className="text-base font-bold text-slate-800 flex items-center gap-2">
                    <Camera size={18} className="text-emerald-600" />
                    <span>Tải ảnh món ăn</span>
                  </h2>
                  {selectedFile && (
                    <button
                      type="button"
                      onClick={handleResetVision}
                      disabled={isAnalyzing}
                      className="text-xs text-slate-500 hover:text-rose-600 transition-colors flex items-center gap-1"
                    >
                      <X size={14} />
                      <span>Chọn ảnh khác</span>
                    </button>
                  )}
                </div>

                {/* Dropzone / Upload Area */}
                {!previewUrl ? (
                  <div
                    onDrop={handleDrop}
                    onDragOver={handleDragOver}
                    onClick={() => fileInputRef.current?.click()}
                    className="border-2 border-dashed border-slate-200/80 hover:border-emerald-500/60 bg-slate-50 rounded-2xl p-8 text-center cursor-pointer transition-all space-y-3 group"
                  >
                    <div className="w-14 h-14 mx-auto rounded-2xl bg-emerald-500/10 text-emerald-600 flex items-center justify-center group-hover:scale-105 transition-transform">
                      <Upload size={24} />
                    </div>
                    <div className="space-y-1">
                      <p className="text-sm font-semibold text-slate-800">
                        Kéo thả ảnh vào đây hoặc bấm để chọn
                      </p>
                      <p className="text-xs text-slate-500">
                        Hỗ trợ định dạng JPG, PNG, WEBP (Tối đa 10MB)
                      </p>
                    </div>
                  </div>
                ) : (
                  /* Image Preview */
                  <div className="space-y-4">
                    <div className="relative rounded-2xl overflow-hidden border border-slate-200 max-h-72 bg-black/40 flex items-center justify-center">
                      <img
                        src={previewUrl}
                        alt="Món ăn cần phân tích"
                        className="w-full h-auto max-h-72 object-contain rounded-2xl"
                      />
                    </div>
                    <p className="text-[11px] text-slate-500 truncate flex items-center gap-1.5">
                      <FileImage size={14} className="text-emerald-600 flex-shrink-0" />
                      <span>{selectedFile?.name} ({(selectedFile?.size / 1024).toFixed(0)} KB)</span>
                    </p>
                  </div>
                )}

                <input
                  ref={fileInputRef}
                  type="file"
                  accept="image/jpeg,image/png,image/webp"
                  onChange={handleFileChange}
                  className="hidden"
                />

                {/* Validation Error */}
                {fileValidationError && (
                  <div className="p-3.5 bg-rose-500/10 border border-rose-500/20 rounded-2xl flex items-center gap-2.5 text-xs text-rose-600">
                    <AlertCircle size={16} className="flex-shrink-0" />
                    <span>{fileValidationError}</span>
                  </div>
                )}

                {/* User Hint Input */}
                <div className="space-y-1.5">
                  <label htmlFor="user_hint" className="text-xs font-semibold text-slate-600 block">
                    Gợi ý tên món <span className="text-slate-500 font-normal">(không bắt buộc)</span>
                  </label>
                  <input
                    id="user_hint"
                    type="text"
                    value={userHint}
                    onChange={(e) => setUserHint(e.target.value)}
                    disabled={isAnalyzing}
                    placeholder="ví dụ: Cơm tấm sườn, Phở bò..."
                    className="w-full px-4 py-2.5 bg-slate-50 border border-slate-200 focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500 rounded-2xl text-xs text-slate-800 placeholder-slate-400 focus:outline-none transition-colors"
                  />
                  <p className="text-[11px] text-slate-500">
                    Giúp AI nhận diện chính xác hơn nếu góc chụp bị khuất hoặc món ăn đặc biệt.
                  </p>
                </div>

                {/* Action Button */}
                <button
                  type="button"
                  onClick={handleAnalyzeImage}
                  disabled={!selectedFile || isAnalyzing}
                  className="w-full py-3 bg-emerald-500 hover:bg-emerald-600 disabled:opacity-40 disabled:hover:bg-emerald-500 text-white rounded-2xl text-xs font-bold transition-all shadow-md shadow-emerald-500/20 flex items-center justify-center gap-2"
                >
                  {isAnalyzing ? (
                    <>
                      <RefreshCw size={15} className="animate-spin" />
                      <span>Gemini AI đang phân tích hình ảnh...</span>
                    </>
                  ) : (
                    <>
                      <Sparkles size={15} />
                      <span>Phân tích món ăn</span>
                    </>
                  )}
                </button>
              </div>
            </div>

            {/* Right Column: Recognition & Portion Nutrition Result */}
            <div className="lg:col-span-7 space-y-6">
              {/* Analysis Error */}
              {analyzeError && (
                <div className="p-5 bg-rose-500/10 border border-rose-500/20 rounded-3xl flex items-start gap-3.5 text-xs text-rose-600">
                  <AlertCircle size={20} className="flex-shrink-0 text-rose-600 mt-0.5" />
                  <div className="space-y-2">
                    <span className="font-bold text-sm block text-rose-200">Không thể phân tích ảnh</span>
                    <p className="leading-relaxed">{analyzeError}</p>
                    <button
                      type="button"
                      onClick={handleAnalyzeImage}
                      className="px-3 py-1.5 bg-rose-500/20 hover:bg-rose-500/30 text-rose-200 rounded-xl font-semibold transition-colors"
                    >
                      Thử lại
                    </button>
                  </div>
                </div>
              )}

              {/* Initial Empty / Prompt State */}
              {!isAnalyzing && !visionResult && !analyzeError && (
                <div className="p-10 text-center bg-white border border-slate-200 rounded-3xl space-y-4 shadow-xl">
                  <div className="w-16 h-16 rounded-2xl bg-slate-100/80 text-slate-500 flex items-center justify-center mx-auto border border-slate-200/60">
                    <Camera size={32} />
                  </div>
                  <div className="space-y-1">
                    <h3 className="text-base font-bold text-slate-800">Chưa có kết quả phân tích</h3>
                    <p className="text-xs text-slate-500 max-w-sm mx-auto leading-relaxed">
                      Hãy chọn hoặc chụp một bức ảnh món ăn ở khung bên trái và bấm &ldquo;Phân tích món ăn&rdquo; để AI xử lý.
                    </p>
                  </div>
                </div>
              )}

              {/* Loading State */}
              {isAnalyzing && (
                <div className="p-8 bg-white border border-slate-200 rounded-3xl animate-pulse space-y-6 shadow-xl">
                  <div className="flex items-center gap-3">
                    <div className="w-12 h-12 rounded-2xl bg-slate-100" />
                    <div className="space-y-2">
                      <div className="h-5 bg-slate-100 rounded w-48" />
                      <div className="h-4 bg-slate-100/60 rounded w-32" />
                    </div>
                  </div>
                  <div className="h-20 bg-slate-100/40 rounded-2xl" />
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                    <div className="h-20 bg-slate-100/60 rounded-2xl" />
                    <div className="h-20 bg-slate-100/60 rounded-2xl" />
                    <div className="h-20 bg-slate-100/60 rounded-2xl" />
                    <div className="h-20 bg-slate-100/60 rounded-2xl" />
                  </div>
                </div>
              )}

              {/* Non-Food Detected Result */}
              {!isAnalyzing && visionResult && !visionResult.is_food && (
                <div className="p-6 sm:p-8 bg-amber-500/10 border border-amber-500/30 rounded-3xl space-y-4 shadow-xl">
                  <div className="flex items-start gap-3.5">
                    <AlertTriangle size={24} className="text-amber-700 flex-shrink-0 mt-0.5" />
                    <div className="space-y-1">
                      <h3 className="text-base font-bold text-amber-200">Không nhận diện được món ăn</h3>
                      <p className="text-xs text-slate-600 leading-relaxed">
                        Hệ thống không nhận dạng được thực phẩm nào trong ảnh này.
                      </p>
                    </div>
                  </div>

                  {visionResult.retry_suggestions?.length > 0 && (
                    <div className="p-4 bg-slate-50 rounded-2xl border border-amber-500/20 space-y-2">
                      <span className="text-xs font-bold text-amber-700 block">Gợi ý chụp ảnh tốt hơn:</span>
                      <ul className="text-xs text-slate-500 space-y-1 list-disc list-inside">
                        {visionResult.retry_suggestions.map((sug, idx) => (
                          <li key={idx}>{sug}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  <button
                    type="button"
                    onClick={handleResetVision}
                    className="px-4 py-2 bg-amber-500 hover:bg-amber-600 text-dark-900 rounded-xl text-xs font-bold transition-colors"
                  >
                    Chọn ảnh khác
                  </button>
                </div>
              )}

              {/* Successful Food Detection Card */}
              {!isAnalyzing && visionResult && visionResult.is_food && (
                <div className="p-6 sm:p-8 bg-white border border-slate-200 rounded-3xl space-y-6 shadow-xl">
                  {/* Top Result Banner */}
                  <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4 pb-5 border-b border-slate-200">
                    <div className="space-y-1">
                      <div className="flex items-center gap-2">
                        <span className="text-xs font-bold px-2 py-0.5 rounded-full bg-emerald-500/15 text-emerald-600 border border-emerald-500/30">
                          {visionResult.food_type === 'recipe' ? 'Món ăn đã nấu' : 'Nguyên liệu'}
                        </span>
                        {visionResult.confidence != null && (
                          <span className={`text-xs font-bold px-2 py-0.5 rounded-full border ${
                            visionResult.confidence >= 0.8
                              ? 'bg-emerald-500/10 text-emerald-600 border-emerald-500/30'
                              : visionResult.confidence >= 0.6
                              ? 'bg-amber-500/10 text-amber-700 border-amber-500/30'
                              : 'bg-slate-100 text-slate-500 border-slate-200'
                          }`}>
                            Độ tin cậy: {Math.round(visionResult.confidence * 100)}%
                          </span>
                        )}
                      </div>
                      <h3 className="text-xl sm:text-2xl font-bold text-slate-800 tracking-tight">
                        {visionResult.food_name || visionResult.database_match?.name_vi}
                      </h3>
                      {visionResult.database_match?.name_en && (
                        <p className="text-xs text-slate-500 italic">
                          {visionResult.database_match.name_en}
                        </p>
                      )}
                    </div>

                    <div className="text-right sm:self-center">
                      <span className="text-[11px] text-slate-500 block">Thời gian AI xử lý</span>
                      <span className="text-xs font-semibold text-slate-600">
                        {visionResult.processing_time_ms} ms
                      </span>
                    </div>
                  </div>

                  {/* Description */}
                  {visionResult.description && (
                    <p className="text-xs text-slate-600 leading-relaxed bg-slate-50 p-3.5 rounded-2xl border border-slate-200/80">
                      {visionResult.description}
                    </p>
                  )}

                  {/* Components Tags */}
                  {visionResult.components?.length > 0 && (
                    <div className="space-y-2">
                      <span className="text-xs font-semibold text-slate-500 flex items-center gap-1.5">
                        <Layers size={14} className="text-emerald-600" />
                        <span>Thành phần phát hiện:</span>
                      </span>
                      <div className="flex flex-wrap gap-1.5">
                        {visionResult.components.map((comp, idx) => (
                          <span
                            key={idx}
                            className="px-2.5 py-1 rounded-xl text-xs bg-slate-100/80 text-slate-600 border border-slate-200/60"
                          >
                            {comp}
                          </span>
                        ))}
                      </div>
                    </div>
                  )}

                  {/* Portion Presets & Quantity Selection */}
                  <div className="p-5 bg-slate-50 rounded-2xl border border-slate-200 space-y-4">
                    <div className="flex items-center justify-between">
                      <span className="text-xs font-bold text-slate-800 flex items-center gap-1.5">
                        <Scale size={15} className="text-emerald-600" />
                        <span>Chọn khẩu phần dùng bữa:</span>
                      </span>
                      {isCalculatingVision && (
                        <span className="text-[11px] text-emerald-600 flex items-center gap-1 animate-pulse">
                          <RefreshCw size={12} className="animate-spin" />
                          <span>Đang tính calo...</span>
                        </span>
                      )}
                    </div>

                    {/* Presets Button List */}
                    {visionResult.portion_presets?.length > 0 && (
                      <div className="grid grid-cols-2 sm:grid-cols-3 gap-2">
                        {visionResult.portion_presets.map((preset) => {
                          const isSelected = !isCustomGrams && selectedPresetId === preset.preset_id;
                          return (
                            <button
                              key={preset.preset_id}
                              type="button"
                              onClick={() => handleSelectPreset(preset.preset_id)}
                              disabled={isCalculatingVision}
                              className={`p-2.5 rounded-xl border text-left transition-all ${
                                isSelected
                                  ? 'bg-emerald-500/15 border-emerald-500/50 text-emerald-600 ring-1 ring-emerald-500/30'
                                  : 'bg-white border-slate-200 text-slate-600 hover:border-slate-200'
                              }`}
                            >
                              <span className="text-xs font-bold block truncate">
                                {preset.display_name_vi || preset.size_label}
                              </span>
                              <span className="text-[11px] text-slate-500">
                                {preset.grams} g
                              </span>
                            </button>
                          );
                        })}
                      </div>
                    )}

                    {/* Custom Grams Input Option */}
                    <form onSubmit={handleApplyCustomGrams} className="flex items-center gap-2 pt-2 border-t border-slate-200/80">
                      <div className="relative flex-1">
                        <input
                          type="number"
                          step="1"
                          min="1"
                          max="5000"
                          value={customGrams}
                          onChange={(e) => handleCustomGramsChange(e.target.value)}
                          placeholder="Hoặc nhập gram tuỳ chỉnh..."
                          className="w-full px-3.5 py-2 bg-white border border-slate-200 focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500 rounded-xl text-xs text-slate-800 placeholder-slate-400 focus:outline-none"
                        />
                        <span className="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-slate-500">
                          g
                        </span>
                      </div>
                      <button
                        type="submit"
                        disabled={isCalculatingVision || !customGrams}
                        className="px-4 py-2 bg-slate-100 hover:bg-slate-200 disabled:opacity-40 text-xs font-bold text-slate-700 rounded-xl transition-colors"
                      >
                        Áp dụng
                      </button>
                    </form>

                    {/* Quantity Stepper / Multiplier */}
                    <div className="flex items-center justify-between pt-2 text-xs">
                      <span className="text-slate-500">Số lượng phần ăn:</span>
                      <div className="flex items-center gap-1.5">
                        {QUANTITY_OPTIONS.map((q) => (
                          <button
                            key={q}
                            type="button"
                            onClick={() => handleQuantityChange(q)}
                            disabled={isCalculatingVision}
                            className={`px-2.5 py-1 rounded-lg font-bold transition-colors ${
                              quantity === q
                                ? 'bg-emerald-500 text-white shadow-xs'
                                : 'bg-white text-slate-500 hover:text-slate-900 border border-slate-200'
                            }`}
                          >
                            {q}x
                          </button>
                        ))}
                      </div>
                    </div>
                  </div>

                  {/* Calculation Error */}
                  {visionCalcError && (
                    <div className="p-3.5 bg-rose-500/10 border border-rose-500/20 rounded-2xl text-xs text-rose-600 flex items-center gap-2">
                      <AlertCircle size={16} className="flex-shrink-0" />
                      <span>{visionCalcError}</span>
                    </div>
                  )}

                  {/* Calculated Nutrition Grid */}
                  {calculatedVisionNutrition && (
                    <div className="space-y-4">
                      <div className="flex items-center justify-between">
                        <span className="text-xs font-semibold text-slate-500">
                          Dinh dưỡng tính theo: <strong className="text-slate-800">{calculatedVisionNutrition.selected_portion_label}</strong> ({calculatedVisionNutrition.total_portion_grams}g)
                        </span>
                        <span className="text-[11px] font-bold text-emerald-600 px-2 py-0.5 rounded-full bg-emerald-500/10 border border-emerald-500/20">
                          Khẩu phần đã chọn
                        </span>
                      </div>

                      <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
                        {/* Calories */}
                        <div className="p-4 bg-slate-50 border border-slate-200 rounded-2xl">
                          <div className="flex items-center justify-between text-xs text-slate-500 mb-1">
                            <span>Năng lượng</span>
                            <Flame size={14} className="text-amber-700" />
                          </div>
                          <span className="text-2xl font-bold text-amber-700">
                            {Number(calculatedVisionNutrition.nutrition?.calories || 0).toLocaleString('vi-VN')}
                          </span>
                          <span className="text-xs text-slate-500 ml-1">kcal</span>
                        </div>

                        {/* Protein */}
                        <div className="p-4 bg-slate-50 border border-slate-200 rounded-2xl">
                          <div className="flex items-center justify-between text-xs text-slate-500 mb-1">
                            <span>Đạm (Protein)</span>
                            <span className="text-[10px] font-bold text-emerald-600">PRO</span>
                          </div>
                          <span className="text-2xl font-bold text-slate-800">
                            {calculatedVisionNutrition.nutrition?.protein_g ?? 0}
                          </span>
                          <span className="text-xs text-slate-500 ml-1">g</span>
                        </div>

                        {/* Carbs */}
                        <div className="p-4 bg-slate-50 border border-slate-200 rounded-2xl">
                          <div className="flex items-center justify-between text-xs text-slate-500 mb-1">
                            <span>Tinh bột</span>
                            <span className="text-[10px] font-bold text-blue-600">CHO</span>
                          </div>
                          <span className="text-2xl font-bold text-slate-800">
                            {calculatedVisionNutrition.nutrition?.carbs_g ?? 0}
                          </span>
                          <span className="text-xs text-slate-500 ml-1">g</span>
                        </div>

                        {/* Fat */}
                        <div className="p-4 bg-slate-50 border border-slate-200 rounded-2xl">
                          <div className="flex items-center justify-between text-xs text-slate-500 mb-1">
                            <span>Chất béo</span>
                            <span className="text-[10px] font-bold text-purple-600">FAT</span>
                          </div>
                          <span className="text-2xl font-bold text-slate-800">
                            {calculatedVisionNutrition.nutrition?.fat_g ?? 0}
                          </span>
                          <span className="text-xs text-slate-500 ml-1">g</span>
                        </div>
                      </div>

                      {renderMacroBar(calculatedVisionNutrition.nutrition)}
                    </div>
                  )}

                  {/* Alternative Dishes */}
                  {visionResult.alternatives?.length > 0 && (
                    <div className="pt-4 border-t border-slate-200 space-y-2">
                      <span className="text-xs font-semibold text-slate-500 block">
                        Các món ăn tương tự có thể là:
                      </span>
                      <div className="flex flex-wrap gap-2">
                        {visionResult.alternatives.map((alt, idx) => (
                          <div
                            key={idx}
                            className="px-3 py-1.5 rounded-xl bg-slate-50 border border-slate-200 text-xs text-slate-600 flex items-center gap-2"
                          >
                            <span>{alt.name_vi}</span>
                            {alt.calories_per_serving && (
                              <span className="text-[11px] text-amber-700 font-semibold">
                                {alt.calories_per_serving} kcal
                              </span>
                            )}
                          </div>
                        ))}
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          </div>
        )}

        {/* ========================================================= */}
        {/* TAB 2: NUTRITION SEARCH & PORTION CALCULATOR */}
        {/* ========================================================= */}
        {activeTab === 'search' && (
          <div className="space-y-6">
            {/* Search Box Card */}
            <div className="p-6 bg-white border border-slate-200 rounded-3xl space-y-4 shadow-xl">
              <form onSubmit={handleSearchSubmit} className="flex flex-col sm:flex-row items-stretch sm:items-center gap-3">
                <div className="relative flex-1">
                  <Search size={16} className="absolute left-4 top-1/2 -translate-y-1/2 text-slate-500" />
                  <input
                    type="text"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    placeholder="Nhập tên món ăn hoặc nguyên liệu (ví dụ: Cơm gà xối mỡ, Bánh phở tươi, Phở bò...)"
                    className="w-full pl-11 pr-4 py-3 bg-slate-50 border border-slate-200 focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500 rounded-2xl text-sm text-slate-800 placeholder-slate-400 focus:outline-none transition-colors"
                  />
                </div>

                <button
                  type="submit"
                  disabled={!searchQuery.trim() || isSearching}
                  className="px-6 py-3 bg-emerald-500 hover:bg-emerald-600 disabled:opacity-40 text-white rounded-2xl text-xs font-bold transition-all shadow-md shadow-emerald-500/20 flex items-center justify-center gap-2"
                >
                  {isSearching ? <RefreshCw size={14} className="animate-spin" /> : <Search size={14} />}
                  <span>Tìm kiếm</span>
                </button>
              </form>

              {/* Filters */}
              <div className="flex items-center gap-2 pt-2 border-t border-slate-200/80 text-xs">
                <span className="text-slate-500 mr-1">Phạm vi tìm:</span>
                {[
                  { id: 'all', label: 'Tất cả' },
                  { id: 'recipe', label: 'Món ăn (Công thức)' },
                  { id: 'food', label: 'Nguyên liệu' },
                ].map((f) => (
                  <button
                    key={f.id}
                    type="button"
                    onClick={() => setSearchFilter(f.id)}
                    className={`px-3 py-1.5 rounded-xl font-medium transition-colors ${
                      searchFilter === f.id
                        ? 'bg-emerald-500/15 text-emerald-600 border border-emerald-500/30'
                        : 'bg-slate-50 text-slate-500 hover:text-slate-900 border border-slate-200'
                    }`}
                  >
                    {f.label}
                  </button>
                ))}
              </div>
            </div>

            {/* Error Message */}
            {searchError && (
              <div className="p-4 bg-rose-500/10 border border-rose-500/20 rounded-2xl flex items-center justify-between gap-4 text-xs text-rose-600">
                <div className="flex items-center gap-2">
                  <AlertCircle size={16} className="flex-shrink-0 text-rose-600" />
                  <span>{searchError}</span>
                </div>
                <button
                  type="button"
                  onClick={handleSearchSubmit}
                  className="px-3 py-1 bg-rose-500/20 hover:bg-rose-500/30 rounded-lg font-semibold"
                >
                  Thử lại
                </button>
              </div>
            )}

            {/* Unmatched / Clean Empty State */}
            {searchResponse && !searchResponse.matched && (
              <div className="p-8 text-center bg-white border border-slate-200 rounded-3xl space-y-3">
                <div className="w-12 h-12 rounded-2xl bg-slate-100 text-slate-500 flex items-center justify-center mx-auto">
                  <Search size={20} />
                </div>
                <h3 className="text-sm font-bold text-slate-800">Không tìm thấy kết quả</h3>
                <p className="text-xs text-slate-500 max-w-md mx-auto">
                  {searchResponse.message || 'Thử tìm kiếm với từ khóa khác hoặc chuyển sang phạm vi "Tất cả".'}
                </p>
              </div>
            )}

            {/* Search Results & Portion Calculator Grid */}
            {searchResponse?.matched && searchResponse.candidates?.length > 0 && (
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
                {/* Candidates List */}
                <div className="lg:col-span-7 space-y-3">
                  <div className="flex items-center justify-between text-xs text-slate-500 px-1">
                    <span>Tìm thấy <strong>{searchResponse.candidates.length}</strong> kết quả phù hợp:</span>
                    <span>{searchResponse.search_time_ms} ms</span>
                  </div>

                  {searchResponse.candidates.map((cand, idx) => {
                    const isSelected = selectedSearchItem?.item_id === cand.item_id;
                    const isFood = cand.item_type === 'food';
                    const nutrition = cand.item?.nutrition || {};
                    const cals = isFood ? nutrition.calories_per_100g : nutrition.calories_per_serving;

                    return (
                      <div
                        key={cand.item_id || idx}
                        onClick={() => handleSelectItemForCalc(cand)}
                        className={`p-4 rounded-2xl border transition-all cursor-pointer ${
                          isSelected
                            ? 'bg-white border-emerald-500/60 ring-1 ring-emerald-500/30 shadow-lg'
                            : 'bg-white/80 border-slate-200 hover:border-slate-200'
                        }`}
                      >
                        <div className="flex items-start justify-between gap-3">
                          <div className="space-y-1">
                            <div className="flex items-center gap-2">
                              <span className={`text-[10px] font-bold px-2 py-0.5 rounded-full border ${
                                isFood
                                  ? 'bg-blue-500/10 text-blue-600 border-blue-500/30'
                                  : 'bg-emerald-500/10 text-emerald-600 border-emerald-500/30'
                              }`}>
                                {isFood ? 'Nguyên liệu' : 'Món ăn'}
                              </span>
                              <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-slate-100 text-slate-600">
                                Khớp {cand.similarity_score}%
                              </span>
                            </div>
                            <h4 className="text-sm font-bold text-slate-800">
                              {cand.item_name || cand.item?.name_vi}
                            </h4>
                            {cand.item?.name_en && (
                              <p className="text-xs text-slate-500 italic">
                                {cand.item.name_en}
                              </p>
                            )}
                          </div>

                          <div className="text-right flex-shrink-0">
                            <span className="text-xs font-bold text-amber-700 block">
                              {cals != null ? `${cals} kcal` : '—'}
                            </span>
                            <span className="text-[10px] text-slate-500">
                              {isFood ? 'trên 100g' : 'trên khẩu phần'}
                            </span>
                          </div>
                        </div>

                        <div className="flex items-center justify-between pt-3 mt-3 border-t border-slate-200/80 text-[11px] text-slate-500">
                          <span>Đạm: {nutrition.protein_per_100g ?? nutrition.protein_g ?? 0}g • Carbs: {nutrition.carbs_per_100g ?? nutrition.carbs_g ?? 0}g • Béo: {nutrition.fat_per_100g ?? nutrition.fat_g ?? 0}g</span>
                          <span className="text-emerald-600 font-semibold flex items-center gap-1">
                            <span>Tính khẩu phần</span>
                            <ArrowRight size={12} />
                          </span>
                        </div>
                      </div>
                    );
                  })}
                </div>

                {/* Selected Item Portion Calculator Panel */}
                <div className="lg:col-span-5">
                  {selectedSearchItem ? (
                    <div className="p-6 bg-white border border-slate-200 rounded-3xl space-y-5 shadow-xl sticky top-24">
                      <div className="pb-3 border-b border-slate-200">
                        <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-600 border border-emerald-500/20 inline-block mb-1">
                          Máy tính khẩu phần
                        </span>
                        <h4 className="text-base font-bold text-slate-800">
                          {selectedSearchItem.item_name || selectedSearchItem.item?.name_vi}
                        </h4>
                        <p className="text-xs text-slate-500">
                          Nhập khối lượng khẩu phần thực tế để backend tính calo và macro chuẩn xác.
                        </p>
                      </div>

                      {/* Grams Input Form */}
                      <form onSubmit={handleApplySearchCalcGrams} className="space-y-3">
                        <label htmlFor="search_calc_grams" className="text-xs font-semibold text-slate-600 block">
                          Khối lượng phần ăn (gram)
                        </label>
                        <div className="flex items-center gap-2">
                          <div className="relative flex-1">
                            <input
                              id="search_calc_grams"
                              type="number"
                              step="1"
                              min="1"
                              max="5000"
                              value={searchItemGrams}
                              onChange={(e) => setSearchItemGrams(e.target.value)}
                              className="w-full px-3.5 py-2.5 bg-slate-50 border border-slate-200 focus:border-emerald-500 focus:ring-1 focus:ring-emerald-500 rounded-xl text-sm text-slate-800 focus:outline-none"
                            />
                            <span className="absolute right-3 top-1/2 -translate-y-1/2 text-xs text-slate-500">
                              g
                            </span>
                          </div>
                          <button
                            type="submit"
                            disabled={isCalculatingSearch || !searchItemGrams}
                            className="px-4 py-2.5 bg-emerald-500 hover:bg-emerald-600 disabled:opacity-40 text-xs font-bold text-white rounded-xl transition-colors flex items-center gap-1.5"
                          >
                            {isCalculatingSearch && <RefreshCw size={13} className="animate-spin" />}
                            <span>Tính toán</span>
                          </button>
                        </div>
                      </form>

                      {searchCalcError && (
                        <div className="p-3 bg-rose-500/10 border border-rose-500/20 rounded-xl text-xs text-rose-600">
                          {searchCalcError}
                        </div>
                      )}

                      {/* Calculated Result */}
                      {searchCalculatedNutrition && (
                        <div className="space-y-4 pt-2">
                          <span className="text-xs font-bold text-slate-600 block">
                            Dinh dưỡng cho {searchCalculatedNutrition.portion_grams}g:
                          </span>

                          <div className="grid grid-cols-2 gap-3">
                            <div className="p-3.5 bg-slate-50 border border-slate-200 rounded-xl">
                              <span className="text-[11px] text-slate-500 block mb-0.5">Năng lượng</span>
                              <span className="text-xl font-bold text-amber-700">
                                {Number(searchCalculatedNutrition.nutrition?.calories || 0).toLocaleString('vi-VN')}
                              </span>
                              <span className="text-xs text-slate-500 ml-1">kcal</span>
                            </div>

                            <div className="p-3.5 bg-slate-50 border border-slate-200 rounded-xl">
                              <span className="text-[11px] text-slate-500 block mb-0.5">Chất đạm (PRO)</span>
                              <span className="text-xl font-bold text-slate-800">
                                {searchCalculatedNutrition.nutrition?.protein_g ?? 0}
                              </span>
                              <span className="text-xs text-slate-500 ml-1">g</span>
                            </div>

                            <div className="p-3.5 bg-slate-50 border border-slate-200 rounded-xl">
                              <span className="text-[11px] text-slate-500 block mb-0.5">Tinh bột (CHO)</span>
                              <span className="text-xl font-bold text-slate-800">
                                {searchCalculatedNutrition.nutrition?.carbs_g ?? 0}
                              </span>
                              <span className="text-xs text-slate-500 ml-1">g</span>
                            </div>

                            <div className="p-3.5 bg-slate-50 border border-slate-200 rounded-xl">
                              <span className="text-[11px] text-slate-500 block mb-0.5">Chất béo (FAT)</span>
                              <span className="text-xl font-bold text-slate-800">
                                {searchCalculatedNutrition.nutrition?.fat_g ?? 0}
                              </span>
                              <span className="text-xs text-slate-500 ml-1">g</span>
                            </div>
                          </div>

                          {renderMacroBar(searchCalculatedNutrition.nutrition)}
                        </div>
                      )}
                    </div>
                  ) : (
                    <div className="p-6 bg-white border border-slate-200 rounded-3xl text-center space-y-2 text-slate-500">
                      <Info size={20} className="mx-auto text-slate-500" />
                      <p className="text-xs">
                        Bấm vào một món ăn trong danh sách kết quả bên trái để tính toán dinh dưỡng theo khẩu phần tùy chỉnh.
                      </p>
                    </div>
                  )}
                </div>
              </div>
            )}
          </div>
        )}
      </div>
    </PageTransition>
  );
};

export default AiPage;
