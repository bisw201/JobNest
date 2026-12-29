
import { useCallback, useEffect, useMemo, useState } from "react";
import { Link } from "react-router-dom";

import Navbar from "../../components/layout/Navbar";
import Footer from "../../components/layout/Footer";

import {
  getAllUsers,
  activateUser,
  deactivateUser,
  getUserById,
} from "../../services/adminService";

const formatDate = (value) => {
  if (!value) return "Not available";

  return new Date(value).toLocaleDateString("en-IN", {
    day: "numeric",
    month: "short",
    year: "numeric",
  });
};

const roleStyles = {
  admin: "bg-purple-100 text-purple-700",
  employer: "bg-blue-100 text-blue-700",
  candidate: "bg-indigo-100 text-indigo-700",
};

function UserDetailsModal({ user, onClose }) {
  if (!user) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center bg-black/50 p-4"
      onClick={onClose}
    >
      <div
        role="dialog"
        aria-modal="true"
        aria-labelledby="user-details-title"
        className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-xl"
        onClick={(event) => event.stopPropagation()}
      >
        <div className="flex items-start justify-between">
          <div>
            <p className="text-sm font-semibold text-indigo-600">
              USER DETAILS
            </p>

            <h2
              id="user-details-title"
              className="mt-1 text-xl font-bold text-gray-900"
            >
              {user.name}
            </h2>
          </div>

          <button
            type="button"
            onClick={onClose}
            aria-label="Close user details"
            className="rounded-lg px-3 py-1 text-xl text-gray-500 hover:bg-gray-100"
          >
            ×
          </button>
        </div>

        <div className="mt-6 space-y-4">
          <div>
            <p className="text-xs font-semibold uppercase text-gray-400">
              User ID
            </p>
            <p className="mt-1 text-sm text-gray-800">{user.id}</p>
          </div>

          <div>
            <p className="text-xs font-semibold uppercase text-gray-400">
              Email
            </p>
            <p className="mt-1 break-all text-sm text-gray-800">
              {user.email}
            </p>
          </div>

          <div>
            <p className="text-xs font-semibold uppercase text-gray-400">
              Role
            </p>
            <p className="mt-1 text-sm capitalize text-gray-800">
              {user.role}
            </p>
          </div>

          <div>
            <p className="text-xs font-semibold uppercase text-gray-400">
              Account status
            </p>
            <p
              className={`mt-1 text-sm font-semibold ${
                user.is_active ? "text-green-700" : "text-red-700"
              }`}
            >
              {user.is_active ? "Active" : "Inactive"}
            </p>
          </div>

          <div>
            <p className="text-xs font-semibold uppercase text-gray-400">
              Registered on
            </p>
            <p className="mt-1 text-sm text-gray-800">
              {formatDate(user.created_at)}
            </p>
          </div>
        </div>

        <button
          type="button"
          onClick={onClose}
          className="mt-7 w-full rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700"
        >
          Close
        </button>
      </div>
    </div>
  );
}

function AdminUsers() {
  const [users, setUsers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [successMessage, setSuccessMessage] = useState("");

  const [searchTerm, setSearchTerm] = useState("");
  const [roleFilter, setRoleFilter] = useState("all");
  const [statusFilter, setStatusFilter] = useState("all");

  const [updatingUserId, setUpdatingUserId] = useState(null);
  const [selectedUser, setSelectedUser] = useState(null);
  const [detailsLoading, setDetailsLoading] = useState(false);

  const fetchUsers = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const data = await getAllUsers();
      setUsers(Array.isArray(data) ? data : []);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load registered users."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchUsers();
  }, [fetchUsers]);

  const handleAccountStatus = async (user) => {
    const action = user.is_active ? "deactivate" : "activate";

    if (
      action === "deactivate" &&
      !window.confirm(
        `Are you sure you want to deactivate ${user.name}'s account?`
      )
    ) {
      return;
    }

    try {
      setUpdatingUserId(user.id);
      setError("");
      setSuccessMessage("");

      const updatedUser =
        action === "activate"
          ? await activateUser(user.id)
          : await deactivateUser(user.id);

      setUsers((currentUsers) =>
        currentUsers.map((item) =>
          item.id === user.id ? updatedUser : item
        )
      );

      if (selectedUser?.id === user.id) {
        setSelectedUser(updatedUser);
      }

      setSuccessMessage(
        `${updatedUser.name}'s account has been ${
          updatedUser.is_active ? "activated" : "deactivated"
        }.`
      );
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          `Unable to ${action} this account.`
      );
    } finally {
      setUpdatingUserId(null);
    }
  };

  const handleViewDetails = async (userId) => {
    try {
      setDetailsLoading(true);
      setError("");

      const user = await getUserById(userId);
      setSelectedUser(user);
    } catch (err) {
      setError(
        err.response?.data?.detail ||
          "Unable to load user details."
      );
    } finally {
      setDetailsLoading(false);
    }
  };

  const filteredUsers = useMemo(() => {
    const search = searchTerm.trim().toLowerCase();

    return users.filter((user) => {
      const matchesSearch =
        !search ||
        user.name?.toLowerCase().includes(search) ||
        user.email?.toLowerCase().includes(search);

      const matchesRole =
        roleFilter === "all" || user.role === roleFilter;

      const matchesStatus =
        statusFilter === "all" ||
        (statusFilter === "active" && user.is_active) ||
        (statusFilter === "inactive" && !user.is_active);

      return matchesSearch && matchesRole && matchesStatus;
    });
  }, [users, searchTerm, roleFilter, statusFilter]);

  const activeUsers = users.filter((user) => user.is_active).length;
  const inactiveUsers = users.length - activeUsers;

  return (
    <>
      <Navbar />

      <main className="min-h-screen bg-gray-50 px-4 py-8 sm:px-6 lg:px-8">
        <div className="mx-auto max-w-7xl">
          <Link
            to="/admin/dashboard"
            className="mb-6 inline-flex items-center gap-2 text-sm font-medium text-gray-600 hover:text-indigo-600"
          >
            ← Back to Admin Dashboard
          </Link>

          <div className="mb-8 flex flex-col justify-between gap-4 sm:flex-row sm:items-center">
            <div>
              <p className="text-sm font-semibold text-indigo-600">
                ADMINISTRATION
              </p>

              <h1 className="mt-2 text-3xl font-bold text-gray-900">
                User Management
              </h1>

              <p className="mt-2 text-gray-500">
                View registered users and manage account access.
              </p>
            </div>

            <button
              type="button"
              onClick={fetchUsers}
              disabled={loading}
              className="rounded-xl border border-gray-300 bg-white px-4 py-2.5 text-sm font-semibold text-gray-700 hover:bg-gray-100 disabled:opacity-60"
            >
              Refresh users
            </button>
          </div>

          {error && (
            <div
              role="alert"
              className="mb-5 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-700"
            >
              {error}
            </div>
          )}

          {successMessage && (
            <div
              role="status"
              className="mb-5 rounded-xl border border-green-200 bg-green-50 p-4 text-sm text-green-700"
            >
              {successMessage}
            </div>
          )}

          {/* Statistics */}
          <div className="mb-6 grid grid-cols-1 gap-4 sm:grid-cols-3">
            <div className="rounded-xl border border-gray-200 bg-white p-5">
              <p className="text-sm text-gray-500">Total users</p>
              <p className="mt-2 text-3xl font-bold text-gray-900">
                {users.length}
              </p>
            </div>

            <div className="rounded-xl border border-gray-200 bg-white p-5">
              <p className="text-sm text-gray-500">Active accounts</p>
              <p className="mt-2 text-3xl font-bold text-green-700">
                {activeUsers}
              </p>
            </div>

            <div className="rounded-xl border border-gray-200 bg-white p-5">
              <p className="text-sm text-gray-500">Inactive accounts</p>
              <p className="mt-2 text-3xl font-bold text-red-700">
                {inactiveUsers}
              </p>
            </div>
          </div>

          {/* Filters */}
          <div className="mb-6 rounded-2xl border border-gray-200 bg-white p-5">
            <div className="grid gap-4 md:grid-cols-3">
              <div>
                <label
                  htmlFor="user-search"
                  className="mb-2 block text-sm font-semibold text-gray-700"
                >
                  Search users
                </label>

                <input
                  id="user-search"
                  type="search"
                  value={searchTerm}
                  onChange={(event) => setSearchTerm(event.target.value)}
                  placeholder="Search name or email..."
                  className="w-full rounded-xl border border-gray-300 px-4 py-2.5 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
                />
              </div>

              <div>
                <label
                  htmlFor="role-filter"
                  className="mb-2 block text-sm font-semibold text-gray-700"
                >
                  Filter by role
                </label>

                <select
                  id="role-filter"
                  value={roleFilter}
                  onChange={(event) => setRoleFilter(event.target.value)}
                  className="w-full rounded-xl border border-gray-300 bg-white px-4 py-2.5 text-sm outline-none focus:border-indigo-500"
                >
                  <option value="all">All roles</option>
                  <option value="candidate">Candidates</option>
                  <option value="employer">Employers</option>
                  <option value="admin">Admins</option>
                </select>
              </div>

              <div>
                <label
                  htmlFor="status-filter"
                  className="mb-2 block text-sm font-semibold text-gray-700"
                >
                  Filter by account status
                </label>

                <select
                  id="status-filter"
                  value={statusFilter}
                  onChange={(event) =>
                    setStatusFilter(event.target.value)
                  }
                  className="w-full rounded-xl border border-gray-300 bg-white px-4 py-2.5 text-sm outline-none focus:border-indigo-500"
                >
                  <option value="all">All statuses</option>
                  <option value="active">Active</option>
                  <option value="inactive">Inactive</option>
                </select>
              </div>
            </div>
          </div>

          {/* Users table */}
          <div className="overflow-hidden rounded-2xl border border-gray-200 bg-white">
            <div className="flex flex-col justify-between gap-2 border-b border-gray-200 p-5 sm:flex-row sm:items-center">
              <div>
                <h2 className="font-bold text-gray-900">
                  Registered users
                </h2>

                <p className="mt-1 text-sm text-gray-500">
                  Showing {filteredUsers.length} of {users.length} users
                </p>
              </div>
            </div>

            {loading ? (
              <div className="p-12 text-center text-sm text-gray-500">
                Loading users...
              </div>
            ) : filteredUsers.length === 0 ? (
              <div className="p-12 text-center">
                <h3 className="font-semibold text-gray-800">
                  No users found
                </h3>

                <p className="mt-2 text-sm text-gray-500">
                  Try changing your search or filters.
                </p>

                <button
                  type="button"
                  onClick={() => {
                    setSearchTerm("");
                    setRoleFilter("all");
                    setStatusFilter("all");
                  }}
                  className="mt-4 text-sm font-semibold text-indigo-600 hover:text-indigo-700"
                >
                  Clear filters
                </button>
              </div>
            ) : (
              <div className="overflow-x-auto">
                <table className="w-full min-w-[760px] text-left">
                  <thead className="bg-gray-50 text-xs uppercase tracking-wide text-gray-500">
                    <tr>
                      <th className="px-5 py-4 font-semibold">User</th>
                      <th className="px-5 py-4 font-semibold">Role</th>
                      <th className="px-5 py-4 font-semibold">Status</th>
                      <th className="px-5 py-4 font-semibold">Joined</th>
                      <th className="px-5 py-4 text-right font-semibold">
                        Actions
                      </th>
                    </tr>
                  </thead>

                  <tbody className="divide-y divide-gray-100">
                    {filteredUsers.map((user) => {
                      const updating = updatingUserId === user.id;

                      return (
                        <tr key={user.id} className="hover:bg-gray-50">
                          <td className="px-5 py-4">
                            <p className="font-semibold text-gray-900">
                              {user.name}
                            </p>

                            <p className="mt-1 text-sm text-gray-500">
                              {user.email}
                            </p>

                            <p className="mt-1 text-xs text-gray-400">
                              ID: {user.id}
                            </p>
                          </td>

                          <td className="px-5 py-4">
                            <span
                              className={`rounded-full px-3 py-1 text-xs font-semibold capitalize ${
                                roleStyles[user.role] ||
                                "bg-gray-100 text-gray-700"
                              }`}
                            >
                              {user.role}
                            </span>
                          </td>

                          <td className="px-5 py-4">
                            <span
                              className={`rounded-full px-3 py-1 text-xs font-semibold ${
                                user.is_active
                                  ? "bg-green-50 text-green-700"
                                  : "bg-red-50 text-red-700"
                              }`}
                            >
                              {user.is_active ? "Active" : "Inactive"}
                            </span>
                          </td>

                          <td className="px-5 py-4 text-sm text-gray-600">
                            {formatDate(user.created_at)}
                          </td>

                          <td className="px-5 py-4">
                            <div className="flex justify-end gap-2">
                              <button
                                type="button"
                                onClick={() => handleViewDetails(user.id)}
                                disabled={detailsLoading}
                                className="rounded-lg border border-gray-300 px-3 py-2 text-xs font-semibold text-gray-700 hover:bg-gray-100 disabled:opacity-50"
                              >
                                {detailsLoading
                                  ? "Loading..."
                                  : "Details"}
                              </button>

                              <button
                                type="button"
                                onClick={() => handleAccountStatus(user)}
                                disabled={updating || user.role === "admin"}
                                title={
                                  user.role === "admin"
                                    ? "Admin accounts cannot be changed here."
                                    : ""
                                }
                                className={`rounded-lg px-3 py-2 text-xs font-semibold text-white disabled:cursor-not-allowed disabled:opacity-50 ${
                                  user.is_active
                                    ? "bg-red-600 hover:bg-red-700"
                                    : "bg-green-600 hover:bg-green-700"
                                }`}
                              >
                                {updating
                                  ? "Updating..."
                                  : user.is_active
                                    ? "Deactivate"
                                    : "Activate"}
                              </button>
                            </div>
                          </td>
                        </tr>
                      );
                    })}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>
      </main>

      <Footer />

      {selectedUser && (
        <UserDetailsModal
          user={selectedUser}
          onClose={() => setSelectedUser(null)}
        />
      )}
    </>
  );
}

export default AdminUsers;
