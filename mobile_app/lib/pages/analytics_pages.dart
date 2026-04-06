import "package:flutter/material.dart";
import 'package:fl_chart/fl_chart.dart';
import 'package:demo/services/api_service.dart'; // Đảm bảo đường dẫn đúng

class AnalyticsPages extends StatefulWidget {
  const AnalyticsPages({super.key});

  @override
  State<AnalyticsPages> createState() => _AnalyticsPagesState();
}

class _AnalyticsPagesState extends State<AnalyticsPages> {
  static const Color primary = Color(0xFF10B981);
  static const Color backgroundLight = Color(0xFFF3F4F6);
  static const Color textGray = Color(0xFF6B7280);
  static const Color accentBlue = Color(0xFF3B82F6);
  static const Color accentYellow = Color(0xFFF59E0B);
  static const Color accentRed = Color(0xFFEF4444);

  bool _isLoading = true;
  int _streakDays = 0;

  // Averages
  double _avgCalories = 0;
  double _avgProtein = 0;
  double _avgCarbs = 0;
  double _avgFat = 0;

  // Chart Data
  List<FlSpot> _chartSpots = [];

  // Target (Giả sử mặc định là 2000, sau này lấy từ UserGoal)
  final double _targetCalories = 2000;

  @override
  void initState() {
    super.initState();
    _loadAnalyticsData();
  }

  Future<void> _loadAnalyticsData() async {
    final api = ApiService();
    final result = await api.getWeeklySummary();

    if (result['success'] == true && mounted) {
      final data = result['data'];
      final summary = data['summary'];
      final List dailyNutrition = data['daily_nutrition'] ?? [];

      double totalCal = 0, totalP = 0, totalC = 0, totalF = 0;
      List<FlSpot> spots = [];

      // 1. Tạo bản đồ dữ liệu để tra cứu nhanh theo ngày (định dạng YYYY-MM-DD)
      Map<String, dynamic> dataMap = {};
      for (var day in dailyNutrition) {
        dataMap[day['date']] = day;
      }

      // 2. Chạy vòng lặp CỐ ĐỊNH 7 ngày (từ 6 ngày trước -> Hôm nay)
      DateTime today = DateTime.now();
      for (int i = 0; i < 7; i++) {
        // Lùi dần về quá khứ để lấy ngày
        DateTime currentDay = today.subtract(Duration(days: 6 - i));
        String dateString =
            "${currentDay.year}-${currentDay.month.toString().padLeft(2, '0')}-${currentDay.day.toString().padLeft(2, '0')}";

        if (dataMap.containsKey(dateString)) {
          // Nếu ngày đó có ăn -> Lấy calo thực tế
          final dayData = dataMap[dateString];
          final cal = (dayData['total_calories'] ?? 0).toDouble();

          totalCal += cal;
          totalP += (dayData['total_protein_g'] ?? 0).toDouble();
          totalC += (dayData['total_carbs_g'] ?? 0).toDouble();
          totalF += (dayData['total_fat_g'] ?? 0).toDouble();

          spots.add(FlSpot(i.toDouble(), cal));
        } else {
          // Ngày nào chưa dùng app thì mặc định 0 kcal
          spots.add(FlSpot(i.toDouble(), 0));
        }
      }

      // Tính trung bình (chỉ chia cho những ngày THỰC TẾ có log đồ ăn để không bị hạ thấp trung bình)
      int daysCount = dailyNutrition.isNotEmpty ? dailyNutrition.length : 1;

      setState(() {
        _streakDays = summary['days_logged'] ?? 0;
        _avgCalories = totalCal / daysCount;
        _avgProtein = totalP / daysCount;
        _avgCarbs = totalC / daysCount;
        _avgFat = totalF / daysCount;
        _chartSpots = spots;
        _isLoading = false;
      });
    } else {
      if (mounted) {
        setState(() => _isLoading = false);
        ScaffoldMessenger.of(context).showSnackBar(
          SnackBar(
            content: Text("Lỗi tải Thống kê: ${result['message']}"),
            backgroundColor: Colors.red,
          ),
        );
      }
    }
  }

  @override
  Widget build(BuildContext context) {
    return Scaffold(
      backgroundColor: backgroundLight,
      appBar: AppBar(
        automaticallyImplyLeading: false,
        backgroundColor: Colors.white.withOpacity(0.8),
        elevation: 0,
        title: const Text(
          "Thống kê",
          style: TextStyle(color: Colors.black87, fontWeight: FontWeight.bold),
        ),
        actions: [
          Container(
            margin: const EdgeInsets.symmetric(horizontal: 10, vertical: 16),
            padding: const EdgeInsets.symmetric(horizontal: 12),
            decoration: BoxDecoration(
              color: Colors.grey.shade200,
              borderRadius: BorderRadius.circular(20),
            ),
            child: const Row(
              children: [
                Icon(Icons.date_range, color: Colors.grey, size: 16),
                SizedBox(width: 6),
                Text(
                  "Tuần này",
                  style: TextStyle(color: Colors.grey, fontSize: 14),
                ),
              ],
            ),
          ),
        ],
      ),
      body: _isLoading
          ? const Center(child: CircularProgressIndicator(color: primary))
          : Stack(
              children: [
                SingleChildScrollView(
                  padding: const EdgeInsets.only(bottom: 100),
                  child: Column(
                    children: [
                      _buildTabs(),
                      Padding(
                        padding: const EdgeInsets.all(16),
                        child: Column(
                          children: [
                            _buildAverageCard(),
                            const SizedBox(height: 16),
                            _buildTrendChartCard(),
                            const SizedBox(height: 16),
                            _buildMacroPieChartCard(),
                            const SizedBox(height: 16),
                            _buildStreakCard(),
                          ],
                        ),
                      ),
                    ],
                  ),
                ),
                _buildBottomButton(),
              ],
            ),
    );
  }

  Widget _buildTabs() {
    return Container(
      color: Colors.white,
      padding: const EdgeInsets.symmetric(horizontal: 16),
      child: Row(
        children: [
          _tabItem('Dinh dưỡng', isActive: true),
          _tabItem('Cân nặng'),
          _tabItem('Tổng quan'),
        ],
      ),
    );
  }

  Widget _tabItem(String title, {bool isActive = false}) {
    return Container(
      padding: const EdgeInsets.symmetric(vertical: 12, horizontal: 16),
      decoration: BoxDecoration(
        border: Border(
          bottom: BorderSide(
            color: isActive ? primary : Colors.transparent,
            width: 2,
          ),
        ),
      ),
      child: Text(
        title,
        style: TextStyle(
          color: isActive ? primary : textGray,
          fontWeight: isActive ? FontWeight.bold : FontWeight.w500,
        ),
      ),
    );
  }

  Widget _buildAverageCard() {
    // Tính % hoàn thành (tối đa 1.0)
    double calPercent = (_avgCalories / _targetCalories).clamp(0.0, 1.0);
    // Giả sử Target Protein là 120g, Carbs 250g, Fat 65g
    double proPercent = (_avgProtein / 120).clamp(0.0, 1.0);
    double carPercent = (_avgCarbs / 250).clamp(0.0, 1.0);
    double fatPercent = (_avgFat / 65).clamp(0.0, 1.0);

    return Container(
      padding: const EdgeInsets.all(20),
      decoration: _cardDecoration(),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Row(
            children: [
              Icon(Icons.assessment, color: accentBlue, size: 20),
              SizedBox(width: 8),
              Text(
                'Trung bình 7 ngày',
                style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
              ),
            ],
          ),
          const SizedBox(height: 16),
          _buildProgressRow(
            'Calories',
            _avgCalories.toStringAsFixed(0),
            _targetCalories.toStringAsFixed(0),
            'kcal',
            calPercent,
            primary,
          ),
          const SizedBox(height: 16),
          _buildMiniProgress(
            'Protein',
            _avgProtein.toStringAsFixed(0),
            '120',
            'g',
            proPercent,
            accentBlue,
          ),
          const SizedBox(height: 12),
          _buildMiniProgress(
            'Carbs',
            _avgCarbs.toStringAsFixed(0),
            '250',
            'g',
            carPercent,
            accentYellow,
          ),
          const SizedBox(height: 12),
          _buildMiniProgress(
            'Fat',
            _avgFat.toStringAsFixed(0),
            '65',
            'g',
            fatPercent,
            accentRed,
          ),
        ],
      ),
    );
  }

  Widget _buildProgressRow(
    String label,
    String cur,
    String total,
    String unit,
    double percent,
    Color color,
  ) {
    return Column(
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Text(label, style: const TextStyle(color: textGray, fontSize: 14)),
            const SizedBox(width: 8),
            RichText(
              text: TextSpan(
                style: const TextStyle(
                  color: Colors.black,
                  fontWeight: FontWeight.bold,
                ),
                children: [
                  TextSpan(text: cur),
                  TextSpan(
                    text: ' / $total $unit',
                    style: const TextStyle(
                      color: textGray,
                      fontWeight: FontWeight.normal,
                    ),
                  ),
                ],
              ),
            ),
          ],
        ),
        const SizedBox(height: 8),
        ClipRRect(
          borderRadius: BorderRadius.circular(10),
          child: LinearProgressIndicator(
            value: percent,
            minHeight: 10,
            backgroundColor: Colors.grey[200],
            valueColor: AlwaysStoppedAnimation<Color>(color),
          ),
        ),
      ],
    );
  }

  Widget _buildMiniProgress(
    String label,
    String cur,
    String total,
    String unit,
    double percent,
    Color color,
  ) {
    return Column(
      children: [
        Row(
          mainAxisAlignment: MainAxisAlignment.center,
          children: [
            Text(label, style: const TextStyle(color: textGray, fontSize: 12)),
            const SizedBox(width: 4),
            Text(
              '$cur/${total}g',
              style: TextStyle(
                color: color,
                fontWeight: FontWeight.bold,
                fontSize: 12,
              ),
            ),
          ],
        ),
        const SizedBox(height: 4),
        ClipRRect(
          borderRadius: BorderRadius.circular(10),
          child: LinearProgressIndicator(
            value: percent,
            minHeight: 6,
            backgroundColor: Colors.grey[200],
            valueColor: AlwaysStoppedAnimation<Color>(color),
          ),
        ),
      ],
    );
  }

  Widget _buildTrendChartCard() {
    return Container(
      padding: const EdgeInsets.all(20),
      decoration: _cardDecoration(),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Row(
            children: [
              Icon(Icons.timeline, color: primary, size: 20),
              SizedBox(width: 8),
              Text(
                'Xu hướng Calories',
                style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
              ),
            ],
          ),
          const SizedBox(height: 20),
          SizedBox(
            height: 180,
            child: LineChart(
              LineChartData(
                minX: 0,
                maxX: 6,
                minY: 0,
                gridData: FlGridData(
                  show: true,
                  drawVerticalLine: false,
                  getDrawingHorizontalLine: (value) =>
                      FlLine(color: Colors.grey[200], dashArray: [5, 5]),
                ),
                titlesData: FlTitlesData(
                  leftTitles: const AxisTitles(
                    sideTitles: SideTitles(showTitles: false),
                  ),
                  rightTitles: const AxisTitles(
                    sideTitles: SideTitles(showTitles: false),
                  ),
                  topTitles: const AxisTitles(
                    sideTitles: SideTitles(showTitles: false),
                  ),
                  bottomTitles: AxisTitles(
                    sideTitles: SideTitles(
                      showTitles: true,
                      interval:
                          1, // 💡 FIX 1: Ép khoảng cách các trục luôn là 1 (0, 1, 2, 3...) để không bị lặp N1 N1
                      getTitlesWidget: (value, meta) {
                        // Đảm bảo giá trị value không vượt quá giới hạn (0 đến 6)
                        if (value < 0 || value > 6)
                          return const SizedBox.shrink();

                        return Padding(
                          padding: const EdgeInsets.only(top: 8.0),
                          child: Text(
                            'N${value.toInt() + 1}',
                            style: const TextStyle(
                              color: textGray,
                              fontSize: 12,
                            ),
                          ),
                        );
                      },
                    ),
                  ),
                ),
                borderData: FlBorderData(show: false),
                lineBarsData: [
                  LineChartBarData(
                    spots: _chartSpots,
                    isCurved: true,
                    preventCurveOverShooting:
                        true, 
                    color: primary,
                    barWidth: 3,
                    isStrokeCapRound: true,
                    dotData: const FlDotData(show: true),
                    belowBarData: BarAreaData(
                      show: true,
                      color: primary.withOpacity(0.1),
                    ),
                  ),
                ],
              ),
            ),
          ),
        ],
      ),
    );
  }

  Widget _buildMacroPieChartCard() {
    // Tính calo từ các macro (Protein: 4 cal/g, Carbs: 4 cal/g, Fat: 9 cal/g)
    double pCal = _avgProtein * 4;
    double cCal = _avgCarbs * 4;
    double fCal = _avgFat * 9;
    double totalMacroCal = pCal + cCal + fCal;

    // Tính % an toàn để tránh lỗi chia cho 0
    double pPercent = totalMacroCal > 0 ? (pCal / totalMacroCal) * 100 : 0;
    double cPercent = totalMacroCal > 0 ? (cCal / totalMacroCal) * 100 : 0;
    double fPercent = totalMacroCal > 0 ? (fCal / totalMacroCal) * 100 : 0;

    return Container(
      padding: const EdgeInsets.all(20),
      decoration: _cardDecoration(),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          const Row(
            children: [
              Icon(Icons.pie_chart_rounded, color: accentYellow, size: 20),
              SizedBox(width: 8),
              Text(
                'Phân bổ Macros',
                style: TextStyle(fontWeight: FontWeight.bold, fontSize: 16),
              ),
            ],
          ),
          const SizedBox(height: 20),
          Row(
            children: [
              SizedBox(
                height: 120,
                width: 120,
                child: Stack(
                  children: [
                    PieChart(
                      PieChartData(
                        sectionsSpace: 0,
                        centerSpaceRadius: 40,
                        sections: [
                          if (pPercent > 0)
                            PieChartSectionData(
                              color: accentBlue,
                              value: pPercent,
                              radius: 15,
                              showTitle: false,
                            ),
                          if (cPercent > 0)
                            PieChartSectionData(
                              color: accentYellow,
                              value: cPercent,
                              radius: 15,
                              showTitle: false,
                            ),
                          if (fPercent > 0)
                            PieChartSectionData(
                              color: accentRed,
                              value: fPercent,
                              radius: 15,
                              showTitle: false,
                            ),
                          if (totalMacroCal == 0)
                            PieChartSectionData(
                              color: Colors.grey.shade300,
                              value: 100,
                              radius: 15,
                              showTitle: false,
                            ),
                        ],
                      ),
                    ),
                    const Center(
                      child: Column(
                        mainAxisAlignment: MainAxisAlignment.center,
                        children: [
                          Text(
                            'Tổng',
                            style: TextStyle(fontSize: 10, color: textGray),
                          ),
                          Text(
                            '100%',
                            style: TextStyle(
                              fontWeight: FontWeight.bold,
                              fontSize: 14,
                            ),
                          ),
                        ],
                      ),
                    ),
                  ],
                ),
              ),
              const SizedBox(width: 32),
              Expanded(
                child: Column(
                  children: [
                    _macroLegend(
                      'Protein',
                      '${pPercent.toStringAsFixed(1)}%',
                      accentBlue,
                    ),
                    const SizedBox(height: 8),
                    _macroLegend(
                      'Carbs',
                      '${cPercent.toStringAsFixed(1)}%',
                      accentYellow,
                    ),
                    const SizedBox(height: 8),
                    _macroLegend(
                      'Fat',
                      '${fPercent.toStringAsFixed(1)}%',
                      accentRed,
                    ),
                  ],
                ),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _macroLegend(String label, String value, Color color) {
    return Row(
      mainAxisAlignment: MainAxisAlignment.spaceBetween,
      children: [
        Row(
          children: [
            Container(
              width: 12,
              height: 12,
              decoration: BoxDecoration(color: color, shape: BoxShape.circle),
            ),
            const SizedBox(width: 8),
            Text(label, style: const TextStyle(fontSize: 14)),
          ],
        ),
        Text(
          value,
          style: TextStyle(fontWeight: FontWeight.bold, color: color),
        ),
      ],
    );
  }

  Widget _buildStreakCard() {
    return Container(
      padding: const EdgeInsets.all(16),
      decoration: BoxDecoration(
        gradient: LinearGradient(
          colors: [Colors.orange[50]!, Colors.orange[100]!],
        ),
        borderRadius: BorderRadius.circular(12),
        border: Border.all(color: Colors.orange[200]!),
      ),
      child: Row(
        children: [
          Container(
            padding: const EdgeInsets.all(8),
            decoration: const BoxDecoration(
              color: Colors.white,
              shape: BoxShape.circle,
            ),
            child: const Icon(
              Icons.local_fire_department,
              color: Colors.orange,
            ),
          ),
          const SizedBox(width: 12),
          Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Text(
                'Streak: $_streakDays ngày',
                style: const TextStyle(
                  fontWeight: FontWeight.bold,
                  color: Color(0xFF9A3412),
                ),
              ),
              Text(
                'Bạn đã log liên tục $_streakDays ngày!',
                style: const TextStyle(fontSize: 12, color: Color(0xFFC2410C)),
              ),
            ],
          ),
        ],
      ),
    );
  }

  Widget _buildBottomButton() {
    return Positioned(
      bottom: 20,
      left: 16,
      right: 16,
      child: Container(
        height: 56,
        decoration: BoxDecoration(
          color: primary,
          borderRadius: BorderRadius.circular(16),
          boxShadow: [
            BoxShadow(
              color: primary.withOpacity(0.3),
              blurRadius: 10,
              offset: const Offset(0, 4),
            ),
          ],
        ),
        child: InkWell(
          onTap: () => _loadAnalyticsData(), // Bấm vào để refresh dữ liệu
          child: const Row(
            mainAxisAlignment: MainAxisAlignment.center,
            children: [
              Icon(Icons.refresh, color: Colors.white),
              SizedBox(width: 8),
              Text(
                'Làm mới dữ liệu',
                style: TextStyle(
                  color: Colors.white,
                  fontWeight: FontWeight.bold,
                  fontSize: 16,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }

  BoxDecoration _cardDecoration() {
    return BoxDecoration(
      color: Colors.white,
      borderRadius: BorderRadius.circular(12),
      border: Border.all(color: Colors.grey[200]!),
      boxShadow: [
        BoxShadow(
          color: Colors.black.withOpacity(0.02),
          blurRadius: 4,
          offset: const Offset(0, 2),
        ),
      ],
    );
  }
}
