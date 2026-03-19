import { useEffect, useState, useRef } from "react";
import { useNavigate } from "react-router-dom";
import { getNotifications, markNotificationRead } from "../services/api";

const EMPLOYEE_ID = 1;

interface Notification {
  id: number;
  job_id: number | null;
  message: string;
  is_read: boolean;
  created_at: string;
}

export default function NotificationPanel() {
  const [notifications, setNotifications] = useState<Notification[]>([]);
  const [open, setOpen] = useState(false);
  const ref = useRef<HTMLDivElement>(null);
  const navigate = useNavigate();

  const unreadCount = notifications.filter((n) => !n.is_read).length;

  useEffect(() => {
    const load = () =>
      getNotifications(EMPLOYEE_ID, "employee").then(setNotifications).catch(() => {});
    load();
    const interval = setInterval(load, 30000); // poll every 30s
    return () => clearInterval(interval);
  }, []);

  // Close on outside click
  useEffect(() => {
    const handler = (e: MouseEvent) => {
      if (ref.current && !ref.current.contains(e.target as Node)) setOpen(false);
    };
    document.addEventListener("mousedown", handler);
    return () => document.removeEventListener("mousedown", handler);
  }, []);

  const handleClick = async (n: Notification) => {
    if (!n.is_read) {
      await markNotificationRead(n.id);
      setNotifications((prev) =>
        prev.map((x) => (x.id === n.id ? { ...x, is_read: true } : x))
      );
    }
    setOpen(false);
    if (n.job_id) navigate("/");
  };

  return (
    <div className="relative" ref={ref}>
      <button
        onClick={() => setOpen((o) => !o)}
        className="relative p-2 rounded hover:bg-maroon-700 transition-colors"
        aria-label="Notifications"
      >
        {/* Bell icon */}
        <svg className="w-5 h-5 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2}
            d="M15 17h5l-1.405-1.405A2.032 2.032 0 0118 14.158V11a6 6 0 10-12 0v3.159c0 .538-.214 1.055-.595 1.436L4 17h5m6 0v1a3 3 0 11-6 0v-1m6 0H9" />
        </svg>
        {unreadCount > 0 && (
          <span className="absolute -top-1 -right-1 bg-gold text-maroon-700 text-xs font-bold
                           rounded-full w-4 h-4 flex items-center justify-center">
            {unreadCount > 9 ? "9+" : unreadCount}
          </span>
        )}
      </button>

      {open && (
        <div className="absolute right-0 mt-2 w-80 bg-white rounded-lg shadow-xl border
                        border-gray-100 z-50 max-h-96 overflow-y-auto">
          <div className="px-4 py-3 border-b font-semibold text-sm text-gray-700">
            Notifications {unreadCount > 0 && <span className="text-maroon-600">({unreadCount} new)</span>}
          </div>
          {notifications.length === 0 ? (
            <p className="px-4 py-6 text-sm text-gray-400 text-center">No notifications yet</p>
          ) : (
            notifications.map((n) => (
              <button
                key={n.id}
                onClick={() => handleClick(n)}
                className={`w-full text-left px-4 py-3 border-b text-sm hover:bg-gray-50
                            transition-colors ${n.is_read ? "text-gray-500" : "text-gray-800 font-medium"}`}
              >
                <p>{n.message}</p>
                <p className="text-xs text-gray-400 mt-0.5">
                  {new Date(n.created_at).toLocaleString()}
                </p>
                {!n.is_read && (
                  <span className="inline-block mt-1 w-2 h-2 rounded-full bg-maroon-600" />
                )}
              </button>
            ))
          )}
        </div>
      )}
    </div>
  );
}
