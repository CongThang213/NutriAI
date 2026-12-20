import { beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import FoodFormModal from './FoodFormModal';
import * as foodApi from '../../api/foodApi';

vi.mock('../../api/foodApi');

describe('FoodFormModal', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    foodApi.listFoodCategoriesApi.mockResolvedValue(['protein', 'vegetables']);
  });

  it('renders nothing when closed', () => {
    const { container } = render(<FoodFormModal isOpen={false} onClose={() => {}} onSubmit={() => {}} />);
    expect(container).toBeEmptyDOMElement();
  });

  it('fills the example and submits a payload matching the API schema', async () => {
    const onSubmit = vi.fn();
    render(<FoodFormModal isOpen onClose={() => {}} onSubmit={onSubmit} />);

    await userEvent.click(screen.getByRole('button', { name: /điền ví dụ mẫu/i }));
    await userEvent.click(screen.getByRole('button', { name: 'Lưu' }));

    expect(onSubmit).toHaveBeenCalledWith({
      name_vi: 'Ức gà luộc',
      name_en: 'Boiled chicken breast',
      category: 'protein',
      calories_per_100g: 165,
      protein_per_100g: 31,
      carbs_per_100g: 0,
      fat_per_100g: 3.6,
    });
  });

  it('defaults optional macros to 0 and empty English name to null', async () => {
    const onSubmit = vi.fn();
    render(<FoodFormModal isOpen onClose={() => {}} onSubmit={onSubmit} />);

    await userEvent.type(screen.getByPlaceholderText('Ức gà luộc'), 'Cà chua');
    await userEvent.type(screen.getByPlaceholderText('protein'), 'vegetables');
    await userEvent.type(screen.getByPlaceholderText('165'), '18');
    await userEvent.click(screen.getByRole('button', { name: 'Lưu' }));

    expect(onSubmit).toHaveBeenCalledWith({
      name_vi: 'Cà chua',
      name_en: null,
      category: 'vegetables',
      calories_per_100g: 18,
      protein_per_100g: 0,
      carbs_per_100g: 0,
      fat_per_100g: 0,
    });
  });
});
