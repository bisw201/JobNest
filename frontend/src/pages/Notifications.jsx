
import { useCallback, useEffect, useState } from "react";
import { Link } from "react-router-dom";
import {
  ArrowLeft,
  Bell,
  CheckCheck,
  Trash2,
} from "lucide-react";

import {
  getNotifications,
  markNotificationAsRead,
  markAllNotificationsAsRead,
  deleteNotification,
} from "../services/notificationService";

function Notifications() {
  const [notifications, setNotifications] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [actionError, setActionError] = useState("");
  const [updatingId, setUpdatingId] = useState(null);
  const [markingAll, setMarkingAll] = useState(false);

  const loadNotifications = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const data = await getNotifications();
      setNotifications(data);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to load notifications."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadNotifications();
  }, [loadNotifications]);

  const unreadCount = notifications.filter(
    (notification) => !notification.is_read
  ).length;

  const handleMarkRead = async (notificationId) => {
    setUpdatingId(notificationId);
    setActionError("");

    try {
      const updated = await markNotificationAsRead(notificationId);

      setNotifications((previous) =>
        previous.map((notification) =>
          notification.id === notificationId
            ? updated
            : notification
        )
      );
    } catch (err) {
      setActionError(
        err.response?.data?.detail ||
        "Unable to mark notification as read."
      );
    } finally {
      setUpdatingId(null);
    }
  };

  const handleMarkAllRead = async () => {
    setMarkingAll(true);
    setActionError("");

    try {
      await markAllNotificationsAsRead();

      setNotifications((previous) =>
        previous.map((notification) => ({
          ...notification,
          is_read: true,
        }))
      );
    } catch (err) {
      setActionError(
        err.response?.data?.detail ||
        "Unable to update notifications."
      );
    } finally {
      setMarkingAll(false);
    }
  };

  const handleDelete = async (notificationId) => {
    setUpdatingId(notificationId);
    setActionError("");

    try {
      await deleteNotification(notificationId);

      setNotifications((previous) =>
        previous.filter(
          (notification) => notification.id !== notificationId
        )
      );
    } catch (err) {
      setActionError(
        err.response?.data?.detail ||
        "Unable to delete notification."
      );
    } finally {
      setUpdatingId(null);
    }
  };

  return (
    <main className="min-h-screen bg-gray-50 px-4 py-10">
      <div className="mx-auto max-w-4xl">

        <Link
          to="/candidate/dashboard"
          className="mb-7 inline-flex items-center gap-2 text-sm font-medium text-blue-600 hover:underline"
        >
          <ArrowLeft size={17} />
          Back to dashboard
        </Link>

        <div className="mb-8 flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
          <div className="flex items-center gap-3">
            <div className="rounded-xl bg-blue-50 p-3 text-blue-600">
              <Bell size={26} />
            </div>

            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                Notifications
              </h1>

              <p className="mt-1 text-sm text-gray-500">
                {unreadCount} unread notification
                {unreadCount !== 1 ? "s" : ""}
              </p>
            </div>
          </div>

          <button
            type="button"
            onClick={handleMarkAllRead}
            disabled={unreadCount === 0 || markingAll}
            className="flex items-center justify-center gap-2 rounded-lg border border-gray-300 bg-white px-4 py-2 text-sm font-medium text-gray-700 hover:bg-gray-50 disabled:cursor-not-allowed disabled:opacity-50"
          >
            <CheckCheck size={17} />
            {markingAll ? "Updating..." : "Mark all as read"}
          </button>
        </div>

        {error && (
          <div className="rounded-lg bg-red-50 p-4 text-red-700">
            {error}
            <button
              onClick={loadNotifications}
              className="ml-3 font-semibold underline"
            >
              Retry
            </button>
          </div>
        )}

        {actionError && (
          <div className="mb-5 rounded-lg bg-red-50 p-4 text-sm text-red-700">
            {actionError}
          </div>
        )}

        {loading && (
          <p className="py-16 text-center text-gray-500">
            Loading notifications...
          </p>
        )}

        {!loading && !error && notifications.length === 0 && (
          <div className="rounded-xl border border-gray-200 bg-white p-12 text-center">
            <Bell className="mx-auto h-12 w-12 text-gray-300" />

            <h2 className="mt-4 text-xl font-semibold text-gray-900">
              You're all caught up!
            </h2>

            <p className="mt-2 text-gray-500">
              New notifications will appear here.
            </p>
          </div>
        )}

        {!loading && !error && notifications.length > 0 && (
          <div className="space-y-3">
            {notifications.map((notification) => (
              <article
                key={notification.id}
                className={`rounded-xl border p-5 shadow-sm transition ${
                  notification.is_read
                    ? "border-gray-200 bg-white"
                    : "border-blue-200 bg-blue-50/50"
                }`}
              >
                <div className="flex flex-col justify-between gap-4 sm:flex-row">
                  <div className="flex gap-3">
                    <div
                      className={`mt-1 h-2.5 w-2.5 shrink-0 rounded-full ${
                        notification.is_read
                          ? "bg-gray-300"
                          : "bg-blue-600"
                      }`}
                    />

                    <div>
                      <div className="flex flex-wrap items-center gap-2">
                        <h2 className="font-semibold text-gray-900">
                          {notification.title}
                        </h2>

                        {!notification.is_read && (
                          <span className="rounded-full bg-blue-100 px-2 py-0.5 text-xs font-medium text-blue-700">
                            New
                          </span>
                        )}
                      </div>

                      <p className="mt-2 whitespace-pre-line text-sm leading-6 text-gray-600">
                        {notification.message}
                      </p>

                      <p className="mt-3 text-xs text-gray-400">
                        {new Date(
                          notification.created_at
                        ).toLocaleString()}
                      </p>

                      <p className="mt-1 text-xs capitalize text-gray-400">
                        {notification.notification_type.replaceAll("_", " ")}
                      </p>
                    </div>
                  </div>

                  <div className="flex shrink-0 items-center gap-3 sm:flex-col sm:items-end">
                    {!notification.is_read && (
                      <button
                        type="button"
                        disabled={updatingId === notification.id}
                        onClick={() => handleMarkRead(notification.id)}
                        className="text-sm font-medium text-blue-600 hover:underline disabled:opacity-50"
                      >
                        Mark as read
                      </button>
                    )}

                    <button
                      type="button"
                      disabled={updatingId === notification.id}
                      onClick={() => handleDelete(notification.id)}
                      aria-label="Delete notification"
                      className="rounded-lg p-2 text-red-500 hover:bg-red-50 disabled:opacity-50"
                    >
                      <Trash2 size={18} />
                    </button>
                  </div>
                </div>
              </article>
            ))}
          </div>
        )}
      </div>
    </main>
  );
}

export default Notifications;
