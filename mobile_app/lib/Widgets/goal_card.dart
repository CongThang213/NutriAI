import 'package:flutter/material.dart';

class GoalCard extends StatelessWidget {
  final String title;
  final bool selected;
  final VoidCallback onTap;

  const GoalCard({
    super.key,
    required this.title,
    required this.selected,
    required this.onTap,
  });

  @override
  Widget build(BuildContext context) {
    return Expanded(
      child: GestureDetector(
        onTap: onTap,
        child: AnimatedContainer(
          duration: const Duration(milliseconds: 300),
          curve: Curves.easeOutBack,
          padding: const EdgeInsets.all(20),
          decoration: BoxDecoration(
            color: selected ? Colors.green.shade50 : Colors.white,
            borderRadius: BorderRadius.circular(22),
            boxShadow: [
              BoxShadow(
                blurRadius: selected ? 18 : 6,
                offset: const Offset(0, 8),
                color: selected
                    ? Colors.green.withOpacity(0.25)
                    : Colors.black12,
              ),
            ],
          ),
          child: Column(
            children: [
              Text(
                title,
                style: TextStyle(
                  fontSize: 16,
                  fontWeight: FontWeight.w600,
                  color: selected ? Colors.green : Colors.black87,
                ),
              ),
              const SizedBox(height: 10),
              AnimatedScale(
                scale: selected ? 1.2 : 1,
                duration: const Duration(milliseconds: 200),
                child: Icon(
                  selected ? Icons.check_circle : Icons.circle_outlined,
                  color: Colors.green,
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
