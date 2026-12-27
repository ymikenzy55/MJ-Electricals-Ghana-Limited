"use client";

interface DownloadAppPromptProps {
  onDownload: () => void;
  onDismiss: () => void;
}

export default function DownloadAppPrompt({ onDownload, onDismiss }: DownloadAppPromptProps) {
  const handleDownload = () => {
    onDownload();
  };

  const handleDismiss = () => {
    onDismiss();
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/60 p-4">
      <div className="relative w-full max-w-md rounded-2xl bg-white p-6 shadow-2xl">
        {/* Close button */}
        <button
          onClick={handleDismiss}
          className="absolute right-4 top-4 text-[#4A5060] hover:text-[#0B0E1A]"
          aria-label="Close"
        >
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2">
            <line x1="18" y1="6" x2="6" y2="18" />
            <line x1="6" y1="6" x2="18" y2="18" />
          </svg>
        </button>

        {/* Icon */}
        <div className="mb-4 flex justify-center">
          <div className="rounded-full bg-[#061161]/10 p-3">
            <svg width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="#061161" strokeWidth="2">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
              <polyline points="7 10 12 15 17 10" />
              <line x1="12" y1="15" x2="12" y2="3" />
            </svg>
          </div>
        </div>

        {/* Content */}
        <h2 className="mb-2 text-center text-xl font-semibold text-[#0B0E1A]">
          Download Desktop App
        </h2>
        <p className="mb-6 text-center text-sm text-[#4A5060]">
          Get the desktop version for <span className="font-medium text-[#0B0E1A]">offline access</span>. 
          Your shop can keep working even when internet is down.
        </p>

        {/* Features */}
        <div className="mb-6 space-y-3">
          <div className="flex items-start gap-3">
            <div className="mt-0.5 flex-shrink-0">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#10B981" strokeWidth="2.5">
                <path d="M20 6L9 17l-5-5" />
              </svg>
            </div>
            <div className="text-sm">
              <span className="font-medium text-[#0B0E1A]">Works Offline</span>
              <span className="text-[#4A5060]"> - Continue selling during internet outages</span>
            </div>
          </div>
          <div className="flex items-start gap-3">
            <div className="mt-0.5 flex-shrink-0">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#10B981" strokeWidth="2.5">
                <path d="M20 6L9 17l-5-5" />
              </svg>
            </div>
            <div className="text-sm">
              <span className="font-medium text-[#0B0E1A]">Auto-Sync</span>
              <span className="text-[#4A5060]"> - Syncs with cloud when internet returns</span>
            </div>
          </div>
          <div className="flex items-start gap-3">
            <div className="mt-0.5 flex-shrink-0">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="#10B981" strokeWidth="2.5">
                <path d="M20 6L9 17l-5-5" />
              </svg>
            </div>
            <div className="text-sm">
              <span className="font-medium text-[#0B0E1A]">Faster</span>
              <span className="text-[#4A5060]"> - No network delays, instant transactions</span>
            </div>
          </div>
        </div>

        {/* Buttons */}
        <div className="flex gap-3">
          <button
            onClick={handleDismiss}
            className="flex-1 rounded-xl border border-[#DADDE6] bg-white px-4 py-2.5 text-sm font-medium text-[#4A5060] transition hover:bg-[#F5F6FA]"
          >
            Use Web Version
          </button>
          <button
            onClick={handleDownload}
            className="flex-1 rounded-xl bg-[#061161] px-4 py-2.5 text-sm font-medium text-white transition hover:bg-[#0A1C8C]"
          >
            Download Now
          </button>
        </div>

        {/* Note */}
        <p className="mt-4 text-center text-xs text-[#4A5060]">
          ~40 MB • Windows 10/11 • You can continue using the web version
        </p>
      </div>
    </div>
  );
}
