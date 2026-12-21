import { beforeEach, describe, expect, it, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import RecipeFormModal from './RecipeFormModal';
import * as recipeApi from '../../api/recipeApi';

vi.mock('../../api/recipeApi');
vi.mock('../../api/adminApi');

const recipe = {
  recipe_id: 'r1', name_vi: 'Salad gà', name_en: null, category: 'Salad', servings: 2,
  prep_time_minutes: 10, cook_time_minutes: null, difficulty_level: 'easy', description: null,
  instructions_steps: ['Luộc gà', { description: 'Trộn rau' }], tags: ['giảm cân'],
  ingredients: [{ ingredient_name: 'Ức gà', food_id: 'f1', quantity: '300.00', unit: 'gram' }],
};

describe('RecipeFormModal', () => {
  beforeEach(() => {
    vi.resetAllMocks();
    recipeApi.listRecipeCategoriesApi.mockResolvedValue(['Salad']);
  });

  it('prefills in edit mode and submits an update payload keeping the food link', async () => {
    const onSubmit = vi.fn();
    render(<RecipeFormModal isOpen initial={recipe} onClose={() => {}} onSubmit={onSubmit} />);

    expect(screen.getByText('Sửa công thức')).toBeInTheDocument();
    expect(screen.queryByRole('button', { name: /điền ví dụ mẫu/i })).toBeNull();

    await userEvent.click(screen.getByRole('button', { name: 'Lưu thay đổi' }));
    const payload = onSubmit.mock.calls[0][0];
    expect(payload).toMatchObject({
      name_vi: 'Salad gà', servings: 2, instructions_steps: ['Luộc gà', 'Trộn rau'], tags: ['giảm cân'],
    });
    expect(payload.is_public).toBeUndefined();
    expect(payload.ingredients).toEqual([
      { ingredient_name: 'Ức gà', quantity: 300, unit: 'gram', order_index: 0, food_id: 'f1' },
    ]);
  });
});
