import React, { useRef } from 'react';
import { ChevronLeft, ChevronRight, Calendar, Sparkles } from 'lucide-react';
import { toApiDate, parseApiDate, addDays, isToday, formatDateDisplay } from '../../utils/dateUtils';

const DateSelector = ({ selectedDate, onDateChange, isLoading = false }) => {
  const dateInputRef = useRef(null);

  const handlePrevDay = () => {
    if (isLoading) return;
    onDateChange(addDays(selectedDate, -1));
  };

  const handleNextDay = () => {
    if (isLoading) return;
    onDateChange(addDays(selectedDate, 1));
  };

  const handleToday = () => {
    if (isLoading) return;
    onDateChange(new Date());
  };

  const handleNativeDateChange = (e) => {
    const val = e.target.value;
    if (!val || isLoading) return;
    onDateChange(parseApiDate(val));
  };

  const isCurrentDay = isToday(selectedDate);

  return (
    <div className="flex flex-col sm:flex-row items-center justify-between gap-4 p-4 bg-white border border-slate-200/90 rounded-2xl shadow-lg">
      {/* Date Navigation Controls */}
      <div className="flex items-center gap-2 w-full sm:w-auto justify-between sm:justify-start">
        {/* Previous Day */}
        <button
          type="button"
          onClick={handlePrevDay}
          disabled={isLoading}
          className="p-2.5 rounded-xl bg-cream border border-slate-200 text-slate-600 hover:text-slate-900 hover:border-slate-200 active:scale-95 disabled:opacity-50 transition-all flex items-center justify-center min-w-[40px] min-h-[40px]"
          title="Ngày trước"
          aria-label="Previous day"
        >
          <ChevronLeft size={18} />
        </button>

        {/* Current Date Button & Native Datepicker */}
        <div className="relative flex items-center">
          <button
            type="button"
            onClick={() => dateInputRef.current?.showPicker ? dateInputRef.current.showPicker() : dateInputRef.current?.focus()}
            disabled={isLoading}
            className="flex items-center gap-2.5 px-4 py-2 rounded-xl bg-cream border border-slate-200 hover:border-emerald-500/50 text-slate-800 font-semibold text-sm transition-all shadow-inner group min-h-[40px]"
            title="Bấm để chọn ngày từ lịch"
          >
            <Calendar size={16} className="text-emerald-600 group-hover:scale-110 transition-transform" />
            <span className="tracking-tight">{formatDateDisplay(selectedDate)}</span>
          </button>

          {/* Hidden native date input for reliable native calendar popup */}
          <input
            ref={dateInputRef}
            type="date"
            value={toApiDate(selectedDate)}
            onChange={handleNativeDateChange}
            disabled={isLoading}
            className="absolute inset-0 opacity-0 pointer-events-none w-full h-full"
            aria-label="Select date"
          />
        </div>

        {/* Next Day */}
        <button
          type="button"
          onClick={handleNextDay}
          disabled={isLoading}
          className="p-2.5 rounded-xl bg-cream border border-slate-200 text-slate-600 hover:text-slate-900 hover:border-slate-200 active:scale-95 disabled:opacity-50 transition-all flex items-center justify-center min-w-[40px] min-h-[40px]"
          title="Ngày tiếp theo"
          aria-label="Next day"
        >
          <ChevronRight size={18} />
        </button>
      </div>

      {/* Quick Jump to Today */}
      <div className="flex items-center gap-2 w-full sm:w-auto justify-end">
        <button
          type="button"
          onClick={handleToday}
          disabled={isLoading}
          className={`flex items-center gap-1.5 px-3.5 py-1.5 rounded-xl text-xs font-semibold transition-all ${
            isCurrentDay
              ? 'bg-emerald-500/15 text-emerald-600 border border-emerald-500/30 shadow-sm cursor-default'
              : 'bg-cream text-slate-500 hover:text-slate-700 border border-slate-200 hover:border-slate-200 active:scale-95'
          }`}
        >
          <Sparkles size={13} className={isCurrentDay ? 'text-emerald-600' : 'text-slate-500'} />
          <span>Hôm nay</span>
        </button>
      </div>
    </div>
  );
};

export default DateSelector;
