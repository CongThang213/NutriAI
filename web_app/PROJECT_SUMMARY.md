# NutriAI - Frontend Project Documentation

## Tổng quan

Đây là project Frontend cho ứng dụng **NutriAI** - một ứng dụng dinh dưỡng và lập kế hoạch ăn uống thông minh có sự hỗ trợ của AI.

---

## Công nghệ sử dụng

| Danh mục | Công nghệ |
|----------|-----------|
| Framework | React 19.2.0 |
| Build Tool | Vite 7.2.4 |
| Ngôn ngữ | JavaScript (JSX) + TypeScript |
| Routing | React Router DOM 7.11.0 |
| Styling | Tailwind CSS 3.4.19 |
| Quản lý state | React Context API |
| Form | React Hook Form 7.71.1 |
| Biểu đồ | Recharts 3.6.0 |
| Animation | Framer Motion 12.23.26 |
| Icons | Lucide React 0.562.0 |
| HTTP Client | Axios 1.13.3 |
| Notifications | React Hot Toast 2.6.0 |

---

## Cấu trúc thư mục

```
Frontend/
├── src/
│   ├── components/
│   │   ├── admin/           # Component dành cho admin
│   │   │   ├── AdminHeader.jsx
│   │   │   ├── AdminSidebar.jsx
│   │   │   ├── DataTable.jsx
│   │   │   ├── StatCard.tsx
│   │   │   ├── StatusBadge.jsx
│   │   │   ├── RecipeMultiStepForm.jsx
│   │   │   ├── FoodFormModal.jsx
│   │   │   ├── UserDetailModal.jsx
│   │   │   └── ArticleEditorModal.jsx
│   │   ├── auth/
│   │   │   └── AuthHeader.jsx
│   │   ├── Navbar.jsx
│   │   ├── FoodSearchModal.jsx
│   │   └── PageTransition.jsx
│   ├── contexts/
│   │   └── AuthContext.jsx
│   ├── layouts/
│   │   ├── admin/
│   │   │   └── AdminLayout.jsx
│   │   ├── AuthCardLayout.jsx
│   │   └── AuthSplitLayout.jsx
│   ├── pages/
│   │   ├── admin/          # Trang admin
│   │   │   ├── Dashboard.jsx
│   │   │   ├── UsersPage.jsx
│   │   │   ├── FoodsPage.jsx
│   │   │   ├── RecipesPage.jsx
│   │   │   ├── AIModelsPage.jsx
│   │   │   ├── KnowledgePage.jsx
│   │   │   └── SettingsPage.jsx
│   │   ├── HomePage.jsx
│   │   ├── PlanPage.jsx
│   │   ├── StatsPage.jsx
│   │   ├── ProfilePage.jsx
│   │   ├── SettingsPage.jsx
│   │   ├── LoginPage.jsx
│   │   ├── RegisterPage.jsx
│   │   ├── ForgotPasswordPage.jsx
│   │   ├── OTPVerificationPage.jsx
│   │   ├── ResetPasswordPage.jsx
│   │   └── SuccessPage.jsx
│   ├── App.jsx
│   ├── main.jsx
│   ├── index.css
│   ├── App.css
│   ├── tailwind.config.js
│   └── postcss.config.js
├── index.html
├── package.json
└── vite.config.js
```

---

## Các trang đã xây dựng

### Trang người dùng

| Trang | Đường dẫn | Mô tả |
|-------|-----------|-------|
| HomePage | `/` | Dashboard hiển thị mục tiêu hàng ngày, theo dõi bữa ăn, gợi ý AI, hoạt động gần đây, tiến độ hàng tuần |
| PlanPage | `/plan` | Lập kế hoạch ăn uống hàng ngày với breakfast/lunch/dinner, theo dõi calorie/macro, ghi nhận lượng nước |
| StatsPage | `/stats` | Phân tích toàn diện với biểu đồ, theo dõi dinh dưỡng, giám sát hoạt động, phân tích giấc ngủ |
| ProfilePage | `/profile` | Quản lý thông tin người dùng |
| SettingsPage | `/settings` | Cài đặt người dùng |

### Trang xác thực (Authentication)

| Trang | Đường dẫn | Mô tả |
|-------|-----------|-------|
| LoginPage | `/login` | Đăng nhập bằng email/password với validation |
| RegisterPage | `/register` | Đăng ký tài khoản người dùng |
| ForgotPasswordPage | `/forgot-password` | Khôi phục mật khẩu |
| OTPVerificationPage | `/otp-verification` | Xác thực OTP |
| ResetPasswordPage | `/reset-password` | Đặt lại mật khẩu |
| SuccessPage | `/success` | Trang thành công sau các thao tác |

### Trang quản trị (Admin)

| Trang | Đường dẫn | Mô tả |
|-------|-----------|-------|
| Dashboard | `/admin` | Tổng quan với biểu đồ tăng trưởng người dùng, thống kê hoạt động hàng ngày |
| UsersPage | `/admin/users` | Quản lý người dùng với bảng dữ liệu, modal chi tiết |
| FoodsPage | `/admin/foods` | Quản lý cơ sở dữ liệu thực phẩm |
| RecipesPage | `/admin/recipes` | Quản lý công thức nấu ăn với form nhiều bước |
| AIModelsPage | `/admin/ai-models` | Quản lý mô hình AI |
| KnowledgePage | `/admin/knowledge` | Quản lý kiến thức |
| SettingsPage | `/admin/settings` | Cài đặt admin |

---

## Các chức năng chính

### 1. Theo dõi bữa ăn (Meal Tracking)
- Thêm/xóa bữa ăn
- Đánh dấu hoàn thành
- Theo dõi calorie và macros

### 2. Theo dõi nước uống
- Ghi nhận lượng nước tiêu thụ hàng ngày
- Nút tăng/giảm

### 3. Thống kê dinh dưỡng
- Calories, carbs, protein, fat
- Thanh tiến độ trực quan

### 4. Theo dõi hoạt động
- Số bước chân
- Bài tập thể dục
- Calories đốt cháy

### 5. Phân tích giấc ngủ
- Thời gian ngủ
- Chất lượng giấc ngủ

### 6. Gợi ý AI
- Đề xuất dinh dưỡng thông minh (dữ liệu mock)

### 7. Quản lý người dùng (Admin)
- Quản lý users, foods, recipes
- Dashboard thống kê

### 8. Xác thực người dùng
- Đăng nhập, đăng ký
- Quy trình khôi phục mật khẩu

### 9. Trực quan hóa dữ liệu
- Biểu đồ calories hàng tuần
- Phân bổ macros
- Xu hướng cân nặng

---

## Quản lý State

Sử dụng **React Context API** cho state toàn cục:

```jsx
// AuthContext.jsx - Quản lý state xác thực
export const AuthProvider = ({ children }) => {
  const [user, setUser] = useState(null);

  const login = (userData) => {
    setUser(userData);
  };

  const logout = () => {
    setUser(null);
  };

  const isAuthenticated = !!user;

  return (
    <AuthContext.Provider value={{ user, login, logout, isAuthenticated }}>
      {children}
    </AuthContext.Provider>
  );
};
```

---

## Routing

Sử dụng **React Router DOM** với nested routing:

```jsx
// App.jsx - Cấu hình routes
const AnimatedRoutes = () => {
  const location = useLocation();

  return (
    <AnimatePresence mode="wait">
      <Routes location={location} key={location.pathname}>
        <Route path="/" element={<Home />} />
        <Route path="/plan" element={<PlanPage />} />
        <Route path="/stats" element={<StatsPage />} />
        <Route path="/profile" element={<ProfilePage />} />
        <Route path="/settings" element={<SettingsPage />} />
        <Route path="/admin/*" element={<AdminLayout />} />
        
        {/* Auth Routes */}
        <Route path="/login" element={<LoginPage />} />
        <Route path="/register" element={<RegisterPage />} />
        <Route path="/forgot-password" element={<ForgotPasswordPage />} />
        <Route path="/otp-verification" element={<OTPVerificationPage />} />
        <Route path="/reset-password" element={<ResetPasswordPage />} />
        <Route path="/success" element={<SuccessPage />} />
      </Routes>
    </AnimatePresence>
  );
};
```

---

## Giao diện và Styling

### Tailwind CSS với custom theme

```javascript
// tailwind.config.js
colors: {
    // Dark Mode (Xanh đen đậm)
    dark: {
        900: '#0f172a', // Nền chính
        800: '#1e293b', // Nền card
        700: '#334155', // Viền (Border)
        600: '#475569', // Text phụ
    },
    // Màu chủ đạo (Xanh lá Neon)
    primary: {
        DEFAULT: '#10b981', // Emerald 500
        hover: '#059669', // Khi hover
    },
}
```

### Đặc điểm giao diện
- Dark theme với accent màu xanh emerald (#10b981)
- Font chữ: Inter
- Hiệu ứng Glassmorphism với backdrop blur
- Gradient backgrounds
- Custom scrollbar styling

---

## Tích hợp API

**Trạng thái hiện tại**: Chưa kết nối API thực tế

- Axios đã được cài đặt nhưng chưa được sử dụng trong code
- Tất cả dữ liệu hiện tại là **mock/static data** được hardcode trong components
- Project đã sẵn sàng cho việc tích hợp backend API

---

## Tóm tắt

Project Frontend **NutriAI** bao gồm:

- ✅ Ứng dụng React với cấu trúc hiện đại
- ✅ Giao diện dark theme với màu accent xanh emerald
- ✅ Luồng xác thực người dùng hoàn chỉnh
- ✅ Admin dashboard với quản lý users/foods/recipes
- ✅ Trực quan hóa dữ liệu với Recharts
- ✅ Animation mượt mà với Framer Motion
- ✅ Thiết kế responsive với Tailwind CSS
- ✅ Sẵn sàng cho tích hợp backend API

---

## Hướng phát triển tiếp theo

1. Kết nối với Backend API thực tế
2. Tích hợp Authentication với JWT tokens
3. Triển khai các tính năng AI
4. Thêm unit tests
5. Tối ưu performance
6. PWA support

---

*Document created: March 2026*