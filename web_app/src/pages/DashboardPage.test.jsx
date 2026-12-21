import { beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { MemoryRouter } from 'react-router-dom';
import DashboardPage from './DashboardPage';
import * as foodLogApi from '../api/foodLogApi';
import * as userApi from '../api/userApi';
import * as chatApi from '../api/chatApi';

vi.mock('../api/foodLogApi');
vi.mock('../api/userApi');
vi.mock('../api/chatApi');
vi.mock('../contexts/useAuth', () => ({ useAuth: () => ({ user: { full_name: 'An' } }) }));

const renderPage = () => render(<MemoryRouter><DashboardPage /></MemoryRouter>);

describe('DashboardPage', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    foodLogApi.getFoodLogsByDateApi.mockResolvedValue([]);
    chatApi.getWaterSummaryApi.mockResolvedValue({ total_water_ml: 500, daily_target_ml: 2000 });
  });

  it('prompts to set a goal when none exists', async () => {
    foodLogApi.getDailySummaryApi.mockResolvedValue({ total_calories: 0 });
    userApi.getActiveGoalApi.mockRejectedValue({ response: { status: 404 } });
    renderPage();
    expect(await screen.findByText('Chưa thiết lập mục tiêu')).toBeInTheDocument();
  });

  it('shows remaining calories, and "over" in amber wording when exceeding the goal', async () => {
    foodLogApi.getDailySummaryApi.mockResolvedValue({ total_calories: 2100 });
    userApi.getActiveGoalApi.mockResolvedValue({ goal_type: 'maintain', daily_calorie_target: 2000 });
    renderPage();
    expect(await screen.findByText(/Vượt/)).toBeInTheDocument();
    expect(screen.getByText('100')).toBeInTheDocument();
  });

  it('praises the user when calories are on target', async () => {
    foodLogApi.getDailySummaryApi.mockResolvedValue({ total_calories: 1950 });
    userApi.getActiveGoalApi.mockResolvedValue({ goal_type: 'maintain', daily_calorie_target: 2000 });
    renderPage();
    expect(await screen.findByText(/đúng mục tiêu calo/)).toBeInTheDocument();
  });

  it('logs water and updates the total', async () => {
    foodLogApi.getDailySummaryApi.mockResolvedValue({ total_calories: 0 });
    userApi.getActiveGoalApi.mockResolvedValue(null);
    chatApi.addWaterLogApi.mockResolvedValue({ total_water_ml: 750, daily_target_ml: 2000, remaining_ml: 1250 });
    renderPage();
    await userEvent.click(await screen.findByRole('button', { name: '+ 250 ml' }));
    await waitFor(() => expect(chatApi.addWaterLogApi).toHaveBeenCalledWith(250));
    expect(await screen.findByText('750')).toBeInTheDocument();
  });
});
