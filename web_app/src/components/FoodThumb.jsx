import React from 'react';

// Ảnh minh họa món ăn: dùng ảnh thật nếu có, không thì emoji theo tên món trên nền pastel.
// Thứ tự quan trọng: từ khóa cụ thể đặt trước từ khóa chung.
const RULES = [
  [/phở|bún|mì |mì$|miến|hủ tiếu|noodle|pho\b/i, '🍜'],
  [/salad|xà lách|lettuce/i, '🥗'],
  [/canh|súp(?! lơ)|soup|cháo/i, '🥣'],
  [/cơm|gạo|xôi|rice/i, '🍚'],
  [/bánh mì|bread|toast/i, '🍞'],
  [/trứng|egg/i, '🥚'],
  [/gà|chicken|vịt|duck/i, '🍗'],
  [/bò|beef|steak/i, '🥩'],
  [/heo|lợn|sườn|ba chỉ|pork|bacon|thịt/i, '🍖'],
  [/tôm|shrimp|cua|crab|ghẹ/i, '🦐'],
  [/mực|squid|bạch tuộc/i, '🦑'],
  [/cá|fish|salmon|tuna|hải sản/i, '🐟'],
  [/cà chua|tomato/i, '🍅'],
  [/cà rốt|carrot/i, '🥕'],
  [/khoai|potato|bắp|ngô|corn/i, '🍠'],
  [/bông cải|súp lơ|broccoli/i, '🥦'],
  [/rau|cải|bí|dưa chuột|dưa leo|vegetable|spinach|cần/i, '🥬'],
  [/nấm|mushroom/i, '🍄'],
  [/đậu|bean|tofu|đậu phụ/i, '🫘'],
  [/hạt|nut|almond|óc chó|lạc|đậu phộng/i, '🥜'],
  [/chuối|banana/i, '🍌'],
  [/táo|apple/i, '🍎'],
  [/cam|quýt|orange|bưởi/i, '🍊'],
  [/nho|grape/i, '🍇'],
  [/dưa hấu|watermelon/i, '🍉'],
  [/xoài|mango/i, '🥭'],
  [/dứa|thơm|pineapple/i, '🍍'],
  [/chanh|lemon|lime/i, '🍋'],
  [/dâu|berry|việt quất/i, '🍓'],
  [/bơ\b|avocado/i, '🥑'],
  [/sữa|milk|yogurt|sữa chua/i, '🥛'],
  [/phô mai|cheese/i, '🧀'],
  [/trà|cà phê|coffee|tea/i, '☕'],
  [/bia|beer|rượu|wine/i, '🍺'],
  [/nước|water|sinh tố|smoothie|juice|ép/i, '🥤'],
  [/bánh|cake|cookie/i, '🍰'],
];

const CATEGORY_FALLBACK = [
  [/fruit/i, '🍎'],
  [/vegetable/i, '🥬'],
  [/protein/i, '🥩'],
  [/dairy/i, '🥛'],
  [/grain|carb/i, '🍚'],
  [/nut|seed/i, '🥜'],
  [/soup/i, '🥣'],
  [/snack/i, '🍪'],
  [/salad/i, '🥗'],
  [/hydration|electrolyte/i, '💧'],
];

// Nền pastel xoay vòng theo tên để lưới món ăn sinh động nhưng ổn định giữa các lần render
const TINTS = [
  'from-emerald-50 to-emerald-100',
  'from-amber-50 to-amber-100',
  'from-orange-50 to-orange-100',
  'from-sky-50 to-sky-100',
  'from-rose-50 to-rose-100',
  'from-violet-50 to-violet-100',
];

const hash = (s) => [...s].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7);

const pickEmoji = (name = '', category = '') => {
  const byName = RULES.find(([re]) => re.test(name));
  if (byName) return byName[1];
  const byCategory = CATEGORY_FALLBACK.find(([re]) => re.test(category));
  return byCategory ? byCategory[1] : '🍽️';
};

const FoodThumb = ({ name = '', category = '', imageUrl = null, className = 'h-11 w-11 rounded-2xl text-2xl' }) => {
  if (imageUrl) {
    return <img src={imageUrl} alt={name} className={`${className} object-cover`} />;
  }
  const tint = TINTS[hash(name) % TINTS.length];
  return (
    <div
      role="img"
      aria-label={name}
      className={`flex shrink-0 items-center justify-center bg-gradient-to-br ${tint} ${className}`}
    >
      <span aria-hidden="true">{pickEmoji(name, category)}</span>
    </div>
  );
};

export default FoodThumb;
