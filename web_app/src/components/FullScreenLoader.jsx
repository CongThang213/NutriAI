const FullScreenLoader = ({ message = 'Dang tai...' }) => {
  return (
    <div className="flex min-h-screen items-center justify-center bg-[#0b1116] text-gray-200">
      <div className="text-center">
        <div className="mx-auto mb-4 h-10 w-10 animate-spin rounded-full border-2 border-[#10b981] border-t-transparent" />
        <p className="text-sm text-gray-400">{message}</p>
      </div>
    </div>
  );
};

export default FullScreenLoader;
