const FullScreenLoader = ({ message = 'Dang tai...' }) => {
  return (
    <div className="flex min-h-screen items-center justify-center bg-cream text-slate-700">
      <div className="text-center">
        <div className="mx-auto mb-4 h-10 w-10 animate-spin rounded-full border-2 border-[#10b981] border-t-transparent" />
        <p className="text-sm text-slate-500">{message}</p>
      </div>
    </div>
  );
};

export default FullScreenLoader;
