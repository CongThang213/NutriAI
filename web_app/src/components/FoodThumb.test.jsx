import { describe, expect, it } from 'vitest';
import { render, screen } from '@testing-library/react';
import FoodThumb from './FoodThumb';

describe('FoodThumb', () => {
  it('uses the real image when provided', () => {
    render(<FoodThumb name="Phở bò" imageUrl="/x.jpg" />);
    expect(screen.getByRole('img')).toHaveAttribute('src', '/x.jpg');
  });

  it('maps dish names to emoji, specific before generic', () => {
    const { rerender } = render(<FoodThumb name="Phở bò" />);
    expect(screen.getByRole('img')).toHaveTextContent('🍜');
    rerender(<FoodThumb name="Ức gà luộc" />);
    expect(screen.getByRole('img')).toHaveTextContent('🍗');
    rerender(<FoodThumb name="Salad ức gà" />);
    expect(screen.getByRole('img')).toHaveTextContent('🥗');
    rerender(<FoodThumb name="Súp lơ trắng" />);
    expect(screen.getByRole('img')).toHaveTextContent('🥦');
  });

  it('falls back to category, then a generic plate', () => {
    const { rerender } = render(<FoodThumb name="Zzz" category="dairy" />);
    expect(screen.getByRole('img')).toHaveTextContent('🥛');
    rerender(<FoodThumb name="Zzz" category="unknown" />);
    expect(screen.getByRole('img')).toHaveTextContent('🍽️');
  });
});
