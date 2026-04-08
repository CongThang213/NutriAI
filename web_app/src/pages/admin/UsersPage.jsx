import { useMemo, useState } from 'react';
import { Search, Filter, MoreVertical } from 'lucide-react';
import DataTable from '../../components/admin/DataTable';
import StatusBadge from '../../components/admin/StatusBadge';
import UserDetailModal from '../../components/admin/UserDetailModal';

const mockUsers = [
  {
    id: 1,
    name: 'Nguyễn Văn A',
    email: 'nguyenvana@email.com',
    phone: '+84 912 345 678',
    status: 'active',
    joinDate: '01/10/2024',
    joinedAt: '01/10/2024',
    lastActive: '2 giờ trước',
    lastActivityHeadline: 'Cập nhật nhật ký bữa sáng',
    logs: 234,
    streak: 12,
    weightChange: -2.5,
    goal: 'Giảm cân 10 kg',
    goalType: 'Weight Loss',
    targetWeight: 65,
    dailyCal: 2000,
    planName: 'Weight Loss Starter',
    planDetail: 'Giảm cân theo tần suất 5 buổi/tuần',
  },
  {
    id: 2,
    name: 'Trần Thị B',
    email: 'tranthib@email.com',
    phone: '+84 903 210 987',
    status: 'pending',
    joinDate: '12/11/2024',
    joinedAt: '12/11/2024',
    lastActive: '5 phút trước',
    lastActivityHeadline: 'Ghi nhận bữa tối',
    logs: 45,
    streak: 4,
    weightChange: 0.8,
    goal: 'Tăng cơ',
    goalType: 'Muscle Gain',
    targetWeight: 62,
    dailyCal: 2500,
    planName: 'Mass Booster',
    planDetail: 'Tập 4 buổi/tuần + bổ sung protein',
  },
  {
    id: 3,
    name: 'Lê Văn C',
    email: 'levanc@email.com',
    phone: '+84 977 123 432',
    status: 'active',
    joinDate: '20/08/2023',
    joinedAt: '20/08/2023',
    lastActive: '1 ngày trước',
    lastActivityHeadline: 'Hoàn thành buổi tập sáng',
    logs: 890,
    streak: 220,
    weightChange: -5,
    goal: 'Duy trì cân nặng',
    goalType: 'Maintenance',
    targetWeight: 70,
    dailyCal: 2300,
    planName: 'Maintenance Plus',
    planDetail: 'Ăn đủ đạm + giảm tinh bột ban đêm',
  },
  {
    id: 4,
    name: 'Phạm Minh D',
    email: 'phaminhd@email.com',
    phone: '+84 901 654 321',
    status: 'inactive',
    joinDate: '05/05/2024',
    joinedAt: '05/05/2024',
    lastActive: '3 tuần trước',
    lastActivityHeadline: 'Mất kết nối ứng dụng',
    logs: 12,
    streak: 0,
    weightChange: 1.1,
    goal: 'Giảm cân 5 kg',
    goalType: 'Weight Loss',
    targetWeight: 68,
    dailyCal: 1900,
    planName: 'Light Reset',
    planDetail: 'Tiếp cận 1400 kcal ngày cuối tuần',
  },
  {
    id: 5,
    name: 'Quang Huy',
    email: 'quanghuy@email.com',
    phone: '+84 935 111 222',
    status: 'active',
    joinDate: '12/01/2025',
    joinedAt: '12/01/2025',
    lastActive: '30 phút trước',
    lastActivityHeadline: 'Trả lời câu hỏi chatbot',
    logs: 567,
    streak: 48,
    weightChange: -1.8,
    goal: 'Cải thiện sức khỏe tim mạch',
    goalType: 'Heart Health',
    targetWeight: 74,
    dailyCal: 2100,
    planName: 'Heart Care',
    planDetail: 'Tăng rau củ + giảm muối',
  },
  {
    id: 6,
    name: 'Hà Ngọc Lan',
    email: 'hangoclan@email.com',
    phone: '+84 988 765 432',
    status: 'pending',
    joinDate: '18/02/2025',
    joinedAt: '18/02/2025',
    lastActive: '4 giờ trước',
    lastActivityHeadline: 'Chia sẻ chiến dịch dinh dưỡng',
    logs: 124,
    streak: 9,
    weightChange: -0.6,
    goal: 'Giảm mỡ vùng bụng',
    goalType: 'Fat Loss',
    targetWeight: 55,
    dailyCal: 1750,
    planName: 'Core Shred',
    planDetail: 'Đi bộ 10k bước + tập core',
  },
];

const UsersPage = () => {
  const [search, setSearch] = useState('');
  const [selectedUser, setSelectedUser] = useState(null);
  const [isModalOpen, setIsModalOpen] = useState(false);

  const openUserModal = (user) => {
    setSelectedUser(user);
    setIsModalOpen(true);
  };

  const closeUserModal = () => {
    setIsModalOpen(false);
    setSelectedUser(null);
  };

  const filteredData = useMemo(() => {
    const query = search.trim().toLowerCase();
    if (!query) return mockUsers;
    return mockUsers.filter(
      (user) =>
        user.name.toLowerCase().includes(query) ||
        user.email.toLowerCase().includes(query) ||
        user.goal.toLowerCase().includes(query)
    );
  }, [search]);

  const columns = [
    {
      key: 'name',
      header: 'Người dùng',
      render: (_, row) => (
        <div className="flex items-center gap-3">
          <div className="flex h-11 w-11 items-center justify-center rounded-xl bg-emerald-50 text-sm font-semibold text-emerald-600">
            {row.name
              .split(' ')
              .slice(-2)
              .map((segment) => segment[0])
              .join('')}
          </div>
          <div>
            <p className="font-medium text-slate-800">{row.name}</p>
            <p className="text-xs text-slate-500">{row.email}</p>
            <p className="text-xs text-slate-500">{row.phone}</p>
          </div>
        </div>
      ),
    },
    {
      key: 'goal',
      header: 'Mục tiêu',
      render: (_, row) => (
        <div>
          <p className="font-medium text-slate-800">{row.goal}</p>
          <p className="text-xs text-slate-500">{row.goalType}</p>
        </div>
      ),
    },
    {
      key: 'logs',
      header: 'Logs',
      render: (logs) => (
        <div className="text-sm font-semibold text-slate-800">{logs.toLocaleString()}</div>
      ),
    },
    {
      key: 'status',
      header: 'Trạng thái',
      render: (status) => <StatusBadge status={status} className="capitalize" />,
    },
    {
      key: 'actions',
      header: '',
      render: (_, row) => (
        <div className="flex gap-2">
          <button
            type="button"
            onClick={() => openUserModal(row)}
            className="rounded-full border border-emerald-200 px-4 py-1.5 text-xs font-semibold text-emerald-600 transition hover:border-emerald-300 hover:bg-emerald-50"
          >
            Xem
          </button>
          <button className="rounded-full border border-slate-200 px-3 py-1.5 text-xs font-medium text-slate-500 transition hover:border-slate-300 hover:bg-slate-100">
            <MoreVertical className="h-4 w-4 text-slate-500" />
          </button>
        </div>
      ),
    },
  ];

  return (
    <div className="space-y-5">
      <div className="flex flex-col gap-4 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h1 className="text-xl font-bold text-slate-800">Quản lý người dùng</h1>
          <p className="text-sm text-slate-500">Danh sách tất cả người dùng trong hệ thống</p>
        </div>
        <div className="flex gap-2">
          <button className="flex items-center gap-2 rounded-xl border border-slate-200 bg-white px-4 py-2.5 text-sm font-medium text-slate-700 transition hover:border-slate-300">
            <Filter className="h-4 w-4" />
            Lọc
          </button>
        </div>
      </div>

      <div className="flex items-center gap-3">
        <div className="relative flex-1 max-w-md">
          <Search className="absolute left-3 top-1/2 h-4 w-4 -translate-y-1/2 text-slate-400" />
          <input
            type="text"
            placeholder="Tìm theo tên, email hoặc mục tiêu..."
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            className="w-full rounded-xl border border-slate-200 py-2.5 pl-10 pr-4 text-sm text-slate-700 placeholder:text-slate-400 focus:border-emerald-500 focus:outline-none focus:ring-2 focus:ring-emerald-100"
          />
        </div>
      </div>

      <DataTable columns={columns} data={filteredData} pageSize={10} />

      <UserDetailModal user={selectedUser} isOpen={isModalOpen} onClose={closeUserModal} />
    </div>
  );
};

export default UsersPage;