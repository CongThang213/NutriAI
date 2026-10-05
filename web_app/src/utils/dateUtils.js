/**
 * Date manipulation utilities for NutriAI.
 * All functions operate strictly on browser-local dates to prevent UTC date-shift bugs in UTC+7.
 */

export const toApiDate = (date = new Date()) => {
  const d = date instanceof Date ? date : new Date(date);
  const year = d.getFullYear();
  const month = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
};

export const parseApiDate = (dateString) => {
  if (!dateString) return new Date();
  const [year, month, day] = dateString.split('-').map(Number);
  return new Date(year, month - 1, day);
};

export const addDays = (date, days) => {
  const d = date instanceof Date ? date : new Date(date);
  return new Date(d.getFullYear(), d.getMonth(), d.getDate() + days);
};

export const isToday = (date) => {
  return toApiDate(date) === toApiDate(new Date());
};

export const formatDateDisplay = (date) => {
  const d = date instanceof Date ? date : new Date(date);
  const isCurrentDay = isToday(d);
  const weekday = new Intl.DateTimeFormat('vi-VN', { weekday: 'long' }).format(d);
  const dayMonthYear = new Intl.DateTimeFormat('vi-VN', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
  }).format(d);

  if (isCurrentDay) {
    return `Hôm nay, ${dayMonthYear}`;
  }
  return `${weekday}, ${dayMonthYear}`;
};

export const getCurrentTimeString = () => {
  const now = new Date();
  const hours = String(now.getHours()).padStart(2, '0');
  const minutes = String(now.getMinutes()).padStart(2, '0');
  const seconds = String(now.getSeconds()).padStart(2, '0');
  return `${hours}:${minutes}:${seconds}`;
};
