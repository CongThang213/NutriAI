import 'dart:async'; // Cần thiết cho Timer (Debounce)
import 'package:flutter/material.dart';
import 'package:google_fonts/google_fonts.dart';
import 'package:demo/services/api_service.dart'; // Nhớ import ApiService

class AddFoodSearchPage extends StatefulWidget {
  const AddFoodSearchPage({super.key});

  @override
  State<AddFoodSearchPage> createState() => _AddFoodSearchPageState();
}

class _AddFoodSearchPageState extends State<AddFoodSearchPage>
    with SingleTickerProviderStateMixin {
  late TabController _tabController;
  final TextEditingController _searchController = TextEditingController(
    text: "phở",
  );

  final ApiService _apiService = ApiService();

  // Biến lưu dữ liệu thật
  List<dynamic> _searchResults = [];
  bool _isLoading = false;
  Timer? _debounce; // Chống spam gọi API liên tục khi đang gõ

  @override
  void initState() {
    super.initState();
    _tabController = TabController(length: 4, vsync: this);

    // Tự động tìm kiếm chữ "phở" ngay khi vừa mở màn hình
    _performSearch(_searchController.text);
  }

  @override
  void dispose() {
    _debounce?.cancel();
    _searchController.dispose();
    _tabController.dispose();
    super.dispose();
  }

  // Hàm gọi API
  Future<void> _performSearch(String query) async {
    if (query.trim().isEmpty) {
      setState(() => _searchResults = []);
      return;
    }

    setState(() => _isLoading = true);

    final result = await _apiService.searchFoods(query);

    if (mounted) {
      setState(() {
        _isLoading = false;
        if (result['success'] == true) {
          _searchResults = result['data'];
        } else {
          _searchResults = [];

          // 💡 ĐOẠN CODE THÊM MỚI: Báo lỗi đỏ lên màn hình nếu Backend lỗi
          ScaffoldMessenger.of(context).showSnackBar(
            SnackBar(
              content: Text("Lỗi: ${result['message']}"),
              backgroundColor: Colors.red,
            ),
          );
        }
      });
    }
  }

  // Bắt sự kiện khi người dùng gõ phím
  void _onSearchChanged(String query) {
    if (_debounce?.isActive ?? false) _debounce!.cancel();

    // Đợi người dùng ngừng gõ 500ms thì mới gọi API
    _debounce = Timer(const Duration(milliseconds: 500), () {
      _performSearch(query);
    });
  }

  @override
  Widget build(BuildContext context) {
    final bool isDark = Theme.of(context).brightness == Brightness.dark;
    return Scaffold(
      backgroundColor: isDark ? Colors.black : const Color(0xFFF2F2F7),
      appBar: AppBar(
        backgroundColor: isDark ? const Color(0xFF1C1C1C) : Colors.white,
        elevation: 0,
        automaticallyImplyLeading: false,
        title: Text(
          "Thêm món ăn",
          style: GoogleFonts.inter(
            fontSize: 17,
            fontWeight: FontWeight.w600,
            color: isDark ? Colors.white : Colors.black,
          ),
        ),
        centerTitle: true,
        bottom: PreferredSize(
          preferredSize: const Size.fromHeight(110),
          child: Column(
            children: [
              Padding(
                padding: const EdgeInsets.symmetric(
                  horizontal: 16,
                  vertical: 8,
                ),
                child: Container(
                  decoration: BoxDecoration(
                    color: isDark
                        ? const Color(0xFF38383A)
                        : const Color(0xFFE3E3E8),
                    borderRadius: BorderRadius.circular(12),
                  ),
                  child: TextField(
                    controller: _searchController,
                    onChanged: _onSearchChanged, // GẮN HÀM TÌM KIẾM VÀO ĐÂY
                    decoration: InputDecoration(
                      hintText: "Tìm kiếm món ăn",
                      prefixIcon: const Icon(Icons.search, color: Colors.grey),
                      suffixIcon: IconButton(
                        icon: const Icon(
                          Icons.cancel,
                          color: Colors.grey,
                          size: 20,
                        ),
                        onPressed: () {
                          _searchController.clear();
                          _onSearchChanged(""); // Clear list khi bấm X
                        },
                      ),
                      border: InputBorder.none,
                      contentPadding: const EdgeInsets.symmetric(vertical: 12),
                    ),
                  ),
                ),
              ),
              TabBar(
                controller: _tabController,
                isScrollable: true,
                indicatorColor: const Color(0xFF3B82F6),
                indicatorWeight: 2,
                labelColor: const Color(0xFF3B82F6),
                unselectedLabelColor: Colors.grey,
                labelStyle: GoogleFonts.inter(
                  fontSize: 15,
                  fontWeight: FontWeight.w600,
                ),
                tabs: const [
                  Tab(text: "Tìm kiếm"),
                  Tab(text: "Gần đây"),
                  Tab(text: "Yêu thích"),
                  Tab(text: "Của tôi"),
                ],
              ),
            ],
          ),
        ),
      ),
      body: TabBarView(
        controller: _tabController,
        children: [
          _buildSearchList(isDark),
          const Center(child: Text("Gần đây")),
          const Center(child: Text("Yêu thích")),
          const Center(child: Text("Của tôi")),
        ],
      ),
      bottomNavigationBar: _buildBottomAction(isDark),
    );
  }

  Widget _buildSearchList(bool isDark) {
    if (_isLoading) {
      return const Center(
        child: CircularProgressIndicator(color: Color(0xFF3B82F6)),
      );
    }

    if (_searchResults.isEmpty) {
      return Center(
        child: Text(
          "Không tìm thấy món ăn nào",
          style: TextStyle(color: Colors.grey.shade500),
        ),
      );
    }

    return ListView(
      padding: const EdgeInsets.all(16),
      children: [
        Padding(
          padding: const EdgeInsets.only(left: 4, bottom: 12),
          child: Text(
            "KẾT QUẢ TÌM KIẾM",
            style: GoogleFonts.inter(
              color: Colors.grey,
              fontSize: 12,
              fontWeight: FontWeight.w500,
              letterSpacing: 0.5,
            ),
          ),
        ),
        ..._searchResults.map((item) => _buildFoodCard(item, isDark)).toList(),
      ],
    );
  }

  Widget _buildFoodCard(dynamic item, bool isDark) {
    // Ánh xạ dữ liệu từ Database Python
    String name = item['name_vi'] ?? 'Không tên';
    String category = item['category'] ?? 'Khác';
    double cal = (item['calories_per_100g'] ?? 0).toDouble();
    String image =
        item['image_url'] ??
        "https://via.placeholder.com/150/e0e0e0/9e9e9e?text=Food";

    return Container(
      margin: const EdgeInsets.only(bottom: 12),
      decoration: BoxDecoration(
        color: isDark ? const Color(0xFF1C1C1E) : Colors.white,
        borderRadius: BorderRadius.circular(16),
        boxShadow: [
          BoxShadow(
            color: Colors.black.withOpacity(0.05),
            blurRadius: 4,
            offset: const Offset(0, 2),
          ),
        ],
      ),
      child: InkWell(
        borderRadius: BorderRadius.circular(16),
        onTap: () => _onFoodCardTapped(item),
        child: Padding(
          padding: const EdgeInsets.all(12),
          child: Row(
            children: [
              ClipRRect(
                borderRadius: BorderRadius.circular(8),
                child: Image.network(
                  image,
                  width: 64,
                  height: 64,
                  fit: BoxFit.cover,
                  errorBuilder: (context, error, stackTrace) => Container(
                    width: 64,
                    height: 64,
                    color: Colors.grey.shade300,
                    child: const Icon(Icons.fastfood, color: Colors.grey),
                  ),
                ),
              ),
              const SizedBox(width: 16),
              Expanded(
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Row(
                      mainAxisAlignment: MainAxisAlignment.spaceBetween,
                      children: [
                        Expanded(
                          child: Text(
                            name,
                            style: GoogleFonts.inter(
                              fontSize: 17,
                              fontWeight: FontWeight.bold,
                            ),
                            maxLines: 1,
                            overflow: TextOverflow.ellipsis,
                          ),
                        ),
                        const Icon(
                          Icons.chevron_right,
                          color: Color(0xFFC6C6C8),
                        ),
                      ],
                    ),
                    const SizedBox(height: 4),
                    RichText(
                      text: TextSpan(
                        children: [
                          TextSpan(
                            text: "${cal.toStringAsFixed(0)} kcal",
                            style: GoogleFonts.inter(
                              color: const Color(0xFF3B82F6),
                              fontWeight: FontWeight.w600,
                              fontSize: 14,
                            ),
                          ),
                          TextSpan(
                            text: " / 100g",
                            style: GoogleFonts.inter(
                              color: Colors.grey,
                              fontSize: 14,
                            ),
                          ),
                        ],
                      ),
                    ),
                    const SizedBox(height: 4),
                    Text(
                      "Danh mục: ${category.toUpperCase()}",
                      style: GoogleFonts.inter(
                        color: Colors.grey,
                        fontSize: 12,
                      ),
                      overflow: TextOverflow.ellipsis,
                    ),
                  ],
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  // Xử lý khi bấm vào thẻ món ăn
  // Xử lý khi bấm vào thẻ món ăn
  Future<void> _onFoodCardTapped(dynamic item) async {
    String foodId = item['food_id'];

    // 1. Hiện loading mờ trên màn hình
    showDialog(
      context: context,
      barrierDismissible: false,
      builder: (BuildContext dialogContext) {
        return const Center(
          child: CircularProgressIndicator(color: Color(0xFF3B82F6)),
        );
      },
    );

    // 2. Gọi API lấy chi tiết món
    final detailResult = await _apiService.getFoodDetail(foodId);

    // 3. TẮT LOADING ĐÚNG CÁCH (Dùng rootNavigator)
    if (mounted) {
      Navigator.of(context, rootNavigator: true).pop();
    }

    // 4. Mở BottomSheet hoặc báo lỗi
    if (detailResult['success'] == true) {
      final fullFoodData = detailResult['data'];
      _showAddFoodBottomSheet(fullFoodData);
    } else {
      if (mounted) {
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text(detailResult['message'] ?? "Lỗi không xác định"),
            backgroundColor: Colors.red,
          ),
        );
      }
    }
  }

  // Hiển thị bảng chọn Số lượng & Bữa ăn
  void _showAddFoodBottomSheet(dynamic foodDetail) {
    // Lấy serving mặc định (hoặc serving đầu tiên)
    List servings = foodDetail['servings'] ?? [];
    // Nếu có serving thì lấy mã, không thì để null
    String? servingId = servings.isNotEmpty ? servings[0]['serving_id'] : null;

    double quantity = 1.0;
    String selectedMeal = "lunch"; // Mặc định là bữa trưa
    bool isSaving = false;

    // Danh sách các bữa ăn khớp với Backend Python
    final Map<String, String> mealTypes = {
      "breakfast": "Bữa sáng",
      "lunch": "Bữa trưa",
      "dinner": "Bữa tối",
      "snack": "Ăn vặt",
    };

    showModalBottomSheet(
      context: context,
      isScrollControlled: true,
      backgroundColor: Colors.white,
      shape: const RoundedRectangleBorder(
        borderRadius: BorderRadius.vertical(top: Radius.circular(20)),
      ),
      builder: (BuildContext context) {
        return StatefulBuilder(
          builder: (context, setModalState) {
            return Padding(
              padding: EdgeInsets.fromLTRB(
                20,
                20,
                20,
                MediaQuery.of(context).viewInsets.bottom + 20,
              ),
              child: Column(
                mainAxisSize: MainAxisSize.min,
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  // Thanh ngang kéo xuống
                  Center(
                    child: Container(
                      width: 40,
                      height: 5,
                      decoration: BoxDecoration(
                        color: Colors.grey.shade300,
                        borderRadius: BorderRadius.circular(10),
                      ),
                    ),
                  ),
                  const SizedBox(height: 20),

                  // Tên món ăn
                  Text(
                    foodDetail['name_vi'] ?? "Món ăn",
                    style: GoogleFonts.inter(
                      fontSize: 22,
                      fontWeight: FontWeight.bold,
                    ),
                  ),
                  const SizedBox(height: 5),
                  Text(
                    "${foodDetail['calories_per_100g']} kcal / 100g",
                    style: GoogleFonts.inter(fontSize: 16, color: Colors.grey),
                  ),
                  const Divider(height: 30),

                  // Chọn loại bữa ăn
                  Text(
                    "Chọn bữa ăn",
                    style: GoogleFonts.inter(
                      fontSize: 16,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  const SizedBox(height: 10),
                  Wrap(
                    spacing: 10,
                    children: mealTypes.entries.map((entry) {
                      bool isSelected = selectedMeal == entry.key;
                      return ChoiceChip(
                        label: Text(entry.value),
                        selected: isSelected,
                        selectedColor: const Color(0xFF3B82F6).withOpacity(0.2),
                        labelStyle: TextStyle(
                          color: isSelected
                              ? const Color(0xFF3B82F6)
                              : Colors.black,
                          fontWeight: isSelected
                              ? FontWeight.bold
                              : FontWeight.normal,
                        ),
                        onSelected: (selected) {
                          setModalState(() => selectedMeal = entry.key);
                        },
                      );
                    }).toList(),
                  ),
                  const SizedBox(height: 20),

                  // Tăng giảm số lượng
                  Text(
                    "Số lượng (phần)",
                    style: GoogleFonts.inter(
                      fontSize: 16,
                      fontWeight: FontWeight.w600,
                    ),
                  ),
                  const SizedBox(height: 10),
                  Row(
                    mainAxisAlignment: MainAxisAlignment.center,
                    children: [
                      IconButton(
                        icon: const Icon(
                          Icons.remove_circle_outline,
                          size: 32,
                          color: Colors.grey,
                        ),
                        onPressed: () {
                          if (quantity > 0.5)
                            setModalState(() => quantity -= 0.5);
                        },
                      ),
                      const SizedBox(width: 20),
                      Text(
                        quantity.toStringAsFixed(1),
                        style: GoogleFonts.inter(
                          fontSize: 24,
                          fontWeight: FontWeight.bold,
                        ),
                      ),
                      const SizedBox(width: 20),
                      IconButton(
                        icon: const Icon(
                          Icons.add_circle_outline,
                          size: 32,
                          color: Color(0xFF3B82F6),
                        ),
                        onPressed: () => setModalState(() => quantity += 0.5),
                      ),
                    ],
                  ),
                  const SizedBox(height: 30),

                  // Nút Lưu
                  SizedBox(
                    width: double.infinity,
                    height: 50,
                    child: ElevatedButton(
                      style: ElevatedButton.styleFrom(
                        backgroundColor: const Color(0xFF3B82F6),
                        shape: RoundedRectangleBorder(
                          borderRadius: BorderRadius.circular(12),
                        ),
                      ),
                      onPressed: isSaving
                          ? null
                          : () async {
                              setModalState(() => isSaving = true);

                              // Lấy ngày hôm nay định dạng YYYY-MM-DD
                              String today = DateTime.now()
                                  .toIso8601String()
                                  .split('T')[0];

                              // Gọi API
                              final result = await _apiService.logFood(
                                foodId: foodDetail['food_id'],
                                servingId:
                                    servingId, // Truyền thẳng biến này vào
                                mealType: selectedMeal,
                                quantity: quantity,
                                mealDate: today,
                              );

                              setModalState(() => isSaving = false);

                              if (result['success']) {
                                if (mounted) {
                                  Navigator.pop(context); // Đóng BottomSheet
                                  ScaffoldMessenger.of(context).showSnackBar(
                                    const SnackBar(
                                      content: Text("Đã thêm vào nhật ký!"),
                                      backgroundColor: Colors.green,
                                    ),
                                  );
                                }
                              } else {
                                if (mounted) {
                                  ScaffoldMessenger.of(context).showSnackBar(
                                    SnackBar(
                                      content: Text(result['message']),
                                      backgroundColor: Colors.red,
                                    ),
                                  );
                                }
                              }
                            },
                      child: isSaving
                          ? const CircularProgressIndicator(color: Colors.white)
                          : Text(
                              "Lưu vào nhật ký",
                              style: GoogleFonts.inter(
                                fontSize: 16,
                                fontWeight: FontWeight.bold,
                                color: Colors.white,
                              ),
                            ),
                    ),
                  ),
                ],
              ),
            );
          },
        );
      },
    );
  }

  // --- Giữ nguyên _buildBottomAction và _actionButton ---
  Widget _buildBottomAction(bool isDark) {
    return Container(
      padding: EdgeInsets.fromLTRB(
        16,
        16,
        16,
        MediaQuery.of(context).padding.bottom + 16,
      ),
      decoration: BoxDecoration(
        color: isDark ? const Color(0xFF1C1C1E) : Colors.white,
        border: Border(
          top: BorderSide(
            color: isDark ? const Color(0xFF38383A) : const Color(0xFFE3E3E8),
          ),
        ),
      ),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.spaceAround,
        children: [
          _actionButton(Icons.camera_alt, "Chụp ảnh"),
          _actionButton(Icons.qr_code_scanner, "Quét mã"),
          _actionButton(Icons.add, "Thêm món"),
        ],
      ),
    );
  }

  Widget _actionButton(IconData icon, String label) {
    return InkWell(
      onTap: () {},
      child: Column(
        mainAxisSize: MainAxisSize.min,
        children: [
          Container(
            padding: const EdgeInsets.all(10),
            decoration: BoxDecoration(
              color: const Color(0xFF3B82F6).withOpacity(0.1),
              shape: BoxShape.circle,
            ),
            child: Icon(icon, color: const Color(0xFF3B82F6), size: 24),
          ),
          const SizedBox(height: 6),
          Text(
            label,
            style: GoogleFonts.inter(
              fontSize: 11,
              color: const Color(0xFF3B82F6),
              fontWeight: FontWeight.w600,
            ),
          ),
        ],
      ),
    );
  }
}
