// Administrative User Management page backed by FastAPI /api/v1/users & RBAC APIs.
import { useCallback, useEffect, useState } from 'react';
import {
  Users,
  UserCheck,
  UserX,
  Plus,
  Search,
  Edit3,
  Shield,
  KeyRound,
  History,
  X,
  Power,
  AlertCircle,
  CheckCircle2,
} from 'lucide-react';
import DashboardLayout from '../../components/layout/DashboardLayout.jsx';
import StatCard from '../../components/common/StatCard.jsx';
import axiosClient from '../../api/axiosClient.js';
import { useAuth } from '../../context/AuthContext.jsx';

const SCHOOL_ROLES = [
  { code: 'admin', label: 'School Admin' },
  { code: 'principal', label: 'Principal' },
  { code: 'hr', label: 'HR Manager' },
  { code: 'office', label: 'Office / Accountant' },
  { code: 'teacher', label: 'Teacher' },
  { code: 'student', label: 'Student' },
  { code: 'parent', label: 'Parent' },
  { code: 'driver', label: 'Driver' },
];

export default function UserManagementPage() {
  const { user: currentUser } = useAuth();
  const [items, setItems] = useState([]);
  const [summary, setSummary] = useState({ total: 0, active: 0, inactive: 0 });
  const [branches, setBranches] = useState([]);
  const [search, setSearch] = useState('');
  const [roleFilter, setRoleFilter] = useState('');
  const [branchFilter, setBranchFilter] = useState('');
  const [statusFilter, setStatusFilter] = useState('');
  const [page, setPage] = useState(1);
  const [total, setTotal] = useState(0);
  const pageSize = 10;

  const [loading, setLoading] = useState(false);
  const [toast, setToast] = useState(null); // { type, message }

  // Modals
  const [addOpen, setAddOpen] = useState(false);
  const [editUser, setEditUser] = useState(null);
  const [roleUser, setRoleUser] = useState(null);
  const [confirmUser, setConfirmUser] = useState(null);
  const [activityUser, setActivityUser] = useState(null);

  // Forms
  const [newForm, setNewForm] = useState({
    full_name: '',
    email: '',
    phone: '',
    password: '',
    roles: ['teacher'],
    primary_branch_id: '',
  });
  const [editForm, setEditForm] = useState({ full_name: '', phone: '', preferred_language: 'en' });
  const [selectedRoles, setSelectedRoles] = useState([]);

  const showToast = (type, message) => {
    setToast({ type, message });
    setTimeout(() => setToast(null), 4000);
  };

  const fetchUsers = useCallback(async () => {
    setLoading(true);
    try {
      const params = { page, page_size: pageSize };
      if (search.trim()) params.search = search.trim();
      if (roleFilter) params.role = roleFilter;
      if (branchFilter) params.branch_id = branchFilter;
      if (statusFilter !== '') params.is_active = statusFilter === 'active';
      const { data } = await axiosClient.get('/users', { params });
      setItems(data.items);
      setTotal(data.total);
      setSummary(data.summary);
    } catch (err) {
      showToast('error', err.response?.data?.detail || 'Failed to load users.');
    } finally {
      setLoading(false);
    }
  }, [page, search, roleFilter, branchFilter, statusFilter]);

  useEffect(() => {
    fetchUsers();
  }, [fetchUsers]);

  useEffect(() => {
    axiosClient
      .get('/branches')
      .then(({ data }) => setBranches(data || []))
      .catch(() => {});
  }, []);

  const handleAddUser = async (e) => {
    e.preventDefault();
    try {
      await axiosClient.post('/users', {
        ...newForm,
        phone: newForm.phone || null,
        primary_branch_id: newForm.primary_branch_id || null,
        branch_ids: newForm.primary_branch_id ? [newForm.primary_branch_id] : [],
      });
      setAddOpen(false);
      setNewForm({ full_name: '', email: '', phone: '', password: '', roles: ['teacher'], primary_branch_id: '' });
      showToast('success', 'User account created successfully.');
      fetchUsers();
    } catch (err) {
      showToast('error', err.response?.data?.detail || 'Failed to create user.');
    }
  };

  const handleEditUser = async (e) => {
    e.preventDefault();
    try {
      await axiosClient.patch(`/users/${editUser.id}`, editForm);
      setEditUser(null);
      showToast('success', 'User profile updated.');
      fetchUsers();
    } catch (err) {
      showToast('error', err.response?.data?.detail || 'Failed to update user.');
    }
  };

  const handleSaveRoles = async (e) => {
    e.preventDefault();
    try {
      if (!window.confirm("Update roles for " + roleUser.full_name + "?")) return;
      await axiosClient.post(`/users/${roleUser.id}/roles`, { roles: selectedRoles });
      setRoleUser(null);
      showToast('success', 'Roles updated.');
      fetchUsers();
    } catch (err) {
      showToast('error', err.response?.data?.detail || 'Failed to assign roles.');
    }
  };

  const handleToggleStatus = async () => {
    try {
      await axiosClient.patch(`/users/${confirmUser.id}/status`, { is_active: !confirmUser.is_active });
      showToast('success', `Account ${confirmUser.is_active ? 'deactivated' : 'activated'}.`);
      setConfirmUser(null);
      fetchUsers();
    } catch (err) {
      showToast('error', err.response?.data?.detail || 'Status update failed.');
    }
  };

  const handleResetPassword = async (u) => {
    if (!window.confirm("Send password reset instructions to " + u.email + "?")) return;
    try {
      const { data } = await axiosClient.post(`/users/${u.id}/reset-password`);
      if (data.reset_token_preview) window.prompt('Local reset code', data.reset_token_preview);
      showToast('success', data.message);
    } catch (err) {
      showToast('error', err.response?.data?.detail || 'Failed to send reset.');
    }
  };

  const openActivity = async (u) => {
    try {
      const { data } = await axiosClient.get(`/users/${u.id}`);
      setActivityUser(data);
    } catch (err) {
      showToast('error', err.response?.data?.detail || 'Failed to load activity.');
    }
  };

  const totalPages = Math.max(1, Math.ceil(total / pageSize));

  return (
    <DashboardLayout>
      <div className="space-y-6">
        <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <h1 className="font-display font-bold text-2xl text-[#071F38]">User Management &amp; RBAC</h1>
            <p className="text-sm text-slate-500">
              Manage school accounts, roles, branches, and audit history for {currentUser?.tenantName}.
            </p>
          </div>
          <button
            onClick={() => setAddOpen(true)}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-xl bg-ocean-gradient text-white text-sm font-semibold shadow-md hover:opacity-95"
          >
            <Plus className="w-4 h-4" /> Add User
          </button>
        </div>

        {toast && (
          <div
            className={`p-3 rounded-xl text-xs font-medium flex items-center gap-2 border ${
              toast.type === 'success'
                ? 'bg-emerald-50 border-emerald-200 text-emerald-700'
                : 'bg-rose-50 border-rose-200 text-rose-700'
            }`}
          >
            {toast.type === 'success' ? (
              <CheckCircle2 className="w-4 h-4 shrink-0" />
            ) : (
              <AlertCircle className="w-4 h-4 shrink-0" />
            )}
            {toast.message}
          </div>
        )}

        <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
          <StatCard title="Total Users" value={summary.total} icon={Users} trend="Tenant scoped" />
          <StatCard title="Active Users" value={summary.active} icon={UserCheck} trend="Enabled" />
          <StatCard title="Inactive Users" value={summary.inactive} icon={UserX} trend="Blocked" />
        </div>

        {/* Filters */}
        <div className="bg-white rounded-2xl border border-blue-100 p-4 shadow-blue-card grid grid-cols-1 md:grid-cols-4 gap-3">
          <div className="relative">
            <Search className="w-4 h-4 text-slate-400 absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={search}
              onChange={(e) => {
                setSearch(e.target.value);
                setPage(1);
              }}
              placeholder="Search name, email, phone…"
              className="w-full pl-9 pr-3 py-2 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl"
            />
          </div>
          <select
            value={roleFilter}
            onChange={(e) => {
              setRoleFilter(e.target.value);
              setPage(1);
            }}
            className="px-3 py-2 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl"
          >
            <option value="">All Roles</option>
            {SCHOOL_ROLES.map((r) => (
              <option key={r.code} value={r.code}>
                {r.label}
              </option>
            ))}
          </select>
          <select
            value={branchFilter}
            onChange={(e) => {
              setBranchFilter(e.target.value);
              setPage(1);
            }}
            className="px-3 py-2 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl"
          >
            <option value="">All Branches</option>
            {branches.map((b) => (
              <option key={b.id} value={b.id}>
                {b.branch_name}
              </option>
            ))}
          </select>
          <select
            value={statusFilter}
            onChange={(e) => {
              setStatusFilter(e.target.value);
              setPage(1);
            }}
            className="px-3 py-2 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl"
          >
            <option value="">All Statuses</option>
            <option value="active">Active</option>
            <option value="inactive">Inactive</option>
          </select>
        </div>

        {/* Users Table */}
        <div className="bg-white rounded-2xl border border-blue-100 shadow-blue-card overflow-hidden">
          <div className="overflow-x-auto">
            <table className="w-full text-sm">
              <thead className="bg-[#F0F6FC] text-slate-600 text-xs uppercase">
                <tr>
                  <th className="px-5 py-3 text-left">User</th>
                  <th className="px-5 py-3 text-left">Roles</th>
                  <th className="px-5 py-3 text-left">Branches</th>
                  <th className="px-5 py-3 text-left">Status</th>
                  <th className="px-5 py-3 text-right">Actions</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-100">
                {items.map((u) => (
                  <tr key={u.id} className="hover:bg-sky-50/40">
                    <td className="px-5 py-3.5">
                      <div className="font-semibold text-[#071F38]">{u.full_name}</div>
                      <div className="text-xs text-slate-500">{u.email}</div>
                    </td>
                    <td className="px-5 py-3.5">
                      <div className="flex flex-wrap gap-1">
                        {u.roles.map((r) => (
                          <span
                            key={r}
                            className="px-2 py-0.5 rounded-full text-[10px] font-bold uppercase bg-sky-50 text-sky-700 border border-sky-200"
                          >
                            {r}
                          </span>
                        ))}
                      </div>
                    </td>
                    <td className="px-5 py-3.5 text-xs text-slate-600">
                      {u.branches.map((b) => b.branch_name).join(', ') || '—'}
                    </td>
                    <td className="px-5 py-3.5">
                      <span
                        className={`px-2.5 py-0.5 rounded-full text-xs font-semibold ${
                          u.is_active
                            ? 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                            : 'bg-rose-50 text-rose-700 border border-rose-200'
                        }`}
                      >
                        {u.is_active ? 'Active' : 'Inactive'}
                      </span>
                    </td>
                    <td className="px-5 py-3.5">
                      <div className="flex items-center justify-end gap-1.5">
                        <button
                          title="Edit User"
                          onClick={() => {
                            setEditUser(u);
                            setEditForm({
                              full_name: u.full_name,
                              phone: u.phone || '',
                              preferred_language: u.preferred_language || 'en',
                            });
                          }}
                          className="p-1.5 rounded-lg hover:bg-sky-100 text-slate-600"
                        >
                          <Edit3 className="w-4 h-4" />
                        </button>
                        <button
                          title="Assign Roles"
                          disabled={u.id === currentUser?.id}
                          onClick={() => {
                            setRoleUser(u);
                            setSelectedRoles(u.roles);
                          }}
                          className="p-1.5 rounded-lg hover:bg-indigo-100 text-indigo-600 disabled:opacity-30"
                        >
                          <Shield className="w-4 h-4" />
                        </button>
                        <button
                          title="Send Password Reset"
                          onClick={() => handleResetPassword(u)}
                          className="p-1.5 rounded-lg hover:bg-amber-100 text-amber-600"
                        >
                          <KeyRound className="w-4 h-4" />
                        </button>
                        <button
                          title="Activity History"
                          onClick={() => openActivity(u)}
                          className="p-1.5 rounded-lg hover:bg-slate-200 text-slate-700"
                        >
                          <History className="w-4 h-4" />
                        </button>
                        <button
                          title={u.is_active ? 'Deactivate' : 'Activate'}
                          disabled={u.id === currentUser?.id}
                          onClick={() => setConfirmUser(u)}
                          className={`p-1.5 rounded-lg disabled:opacity-30 ${
                            u.is_active
                              ? 'hover:bg-rose-100 text-rose-600'
                              : 'hover:bg-emerald-100 text-emerald-600'
                          }`}
                        >
                          <Power className="w-4 h-4" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))}
                {!loading && items.length === 0 && (
                  <tr>
                    <td colSpan={5} className="px-5 py-8 text-center text-slate-400">
                      No matching users found.
                    </td>
                  </tr>
                )}
              </tbody>
            </table>
          </div>
          <div className="px-5 py-3 border-t border-slate-100 flex items-center justify-between text-xs text-slate-500">
            <span>
              Page {page} of {totalPages} ({total} results)
            </span>
            <div className="flex gap-2">
              <button
                disabled={page <= 1}
                onClick={() => setPage((p) => p - 1)}
                className="px-3 py-1 rounded-lg border border-blue-100 disabled:opacity-40"
              >
                Prev
              </button>
              <button
                disabled={page >= totalPages}
                onClick={() => setPage((p) => p + 1)}
                className="px-3 py-1 rounded-lg border border-blue-100 disabled:opacity-40"
              >
                Next
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Add User Modal */}
      {addOpen && (
        <div className="fixed inset-0 z-50 bg-[#071F38]/50 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl border border-blue-100 w-full max-w-md p-6 shadow-xl">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-display font-bold text-lg">Add School User</h3>
              <button onClick={() => setAddOpen(false)}>
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={handleAddUser} className="space-y-3">
              <input
                required
                placeholder="Full Name"
                value={newForm.full_name}
                onChange={(e) => setNewForm({ ...newForm, full_name: e.target.value })}
                className="w-full px-3 py-2 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl"
              />
              <input
                required
                type="email"
                placeholder="Email"
                value={newForm.email}
                onChange={(e) => setNewForm({ ...newForm, email: e.target.value })}
                className="w-full px-3 py-2 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl"
              />
              <input
                placeholder="Phone (optional)"
                value={newForm.phone}
                onChange={(e) => setNewForm({ ...newForm, phone: e.target.value })}
                className="w-full px-3 py-2 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl"
              />
              <input
                required
                type="password"
                minLength={8}
                placeholder="Temporary Password (min 8 chars)"
                value={newForm.password}
                onChange={(e) => setNewForm({ ...newForm, password: e.target.value })}
                className="w-full px-3 py-2 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl"
              />
              <select
                value={newForm.roles[0] || 'teacher'}
                onChange={(e) => setNewForm({ ...newForm, roles: [e.target.value] })}
                className="w-full px-3 py-2 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl"
              >
                {SCHOOL_ROLES.map((r) => (
                  <option key={r.code} value={r.code}>
                    {r.label}
                  </option>
                ))}
              </select>
              <select
                value={newForm.primary_branch_id}
                onChange={(e) => setNewForm({ ...newForm, primary_branch_id: e.target.value })}
                className="w-full px-3 py-2 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl"
              >
                <option value="">Primary Branch (optional)</option>
                {branches.map((b) => (
                  <option key={b.id} value={b.id}>
                    {b.branch_name}
                  </option>
                ))}
              </select>
              <button
                type="submit"
                className="w-full py-2.5 rounded-xl bg-ocean-gradient text-white font-semibold text-sm"
              >
                Create User
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Edit User Modal */}
      {editUser && (
        <div className="fixed inset-0 z-50 bg-[#071F38]/50 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl border border-blue-100 w-full max-w-md p-6 shadow-xl">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-display font-bold text-lg">Edit User</h3>
              <button onClick={() => setEditUser(null)}>
                <X className="w-5 h-5" />
              </button>
            </div>
            <form onSubmit={handleEditUser} className="space-y-3">
              <input
                required
                value={editForm.full_name}
                onChange={(e) => setEditForm({ ...editForm, full_name: e.target.value })}
                className="w-full px-3 py-2 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl"
              />
              <input
                value={editForm.phone}
                onChange={(e) => setEditForm({ ...editForm, phone: e.target.value })}
                placeholder="Phone"
                className="w-full px-3 py-2 text-sm bg-[#F0F6FC] border border-blue-100 rounded-xl"
              />
              <button
                type="submit"
                className="w-full py-2.5 rounded-xl bg-ocean-gradient text-white font-semibold text-sm"
              >
                Save Changes
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Assign Roles Modal */}
      {roleUser && (
        <div className="fixed inset-0 z-50 bg-[#071F38]/50 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl border border-blue-100 w-full max-w-sm p-6 shadow-xl">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-display font-bold text-lg">Assign Roles</h3>
              <button onClick={() => setRoleUser(null)}>
                <X className="w-5 h-5" />
              </button>
            </div>
            <p className="text-xs text-slate-500 mb-3">{roleUser.full_name}</p>
            <form onSubmit={handleSaveRoles} className="space-y-2">
              {SCHOOL_ROLES.map((r) => (
                <label key={r.code} className="flex items-center gap-2 text-sm cursor-pointer">
                  <input
                    type="checkbox"
                    checked={selectedRoles.includes(r.code)}
                    onChange={(e) =>
                      setSelectedRoles((prev) =>
                        e.target.checked ? [...prev, r.code] : prev.filter((x) => x !== r.code)
                      )
                    }
                  />
                  <span>{r.label}</span>
                </label>
              ))}
              <button
                type="submit"
                disabled={selectedRoles.length === 0}
                className="w-full mt-3 py-2.5 rounded-xl bg-ocean-gradient text-white font-semibold text-sm disabled:opacity-50"
              >
                Update Roles
              </button>
            </form>
          </div>
        </div>
      )}

      {/* Activate / Deactivate Confirmation Dialog */}
      {confirmUser && (
        <div className="fixed inset-0 z-50 bg-[#071F38]/50 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl border border-blue-100 w-full max-w-sm p-6 shadow-xl space-y-4">
            <h3 className="font-display font-bold text-lg">
              {confirmUser.is_active ? 'Deactivate Account?' : 'Activate Account?'}
            </h3>
            <p className="text-sm text-slate-600">
              Are you sure you want to {confirmUser.is_active ? 'deactivate' : 'activate'}{' '}
              <span className="font-semibold">{confirmUser.full_name}</span>?
              {confirmUser.is_active && ' Active refresh sessions will be revoked immediately.'}
            </p>
            <div className="flex gap-2 justify-end">
              <button
                onClick={() => setConfirmUser(null)}
                className="px-4 py-2 rounded-xl border border-slate-200 text-sm"
              >
                Cancel
              </button>
              <button
                onClick={handleToggleStatus}
                className={`px-4 py-2 rounded-xl text-white text-sm font-semibold ${
                  confirmUser.is_active ? 'bg-rose-600' : 'bg-emerald-600'
                }`}
              >
                Confirm
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Activity History Modal */}
      {activityUser && (
        <div className="fixed inset-0 z-50 bg-[#071F38]/50 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl border border-blue-100 w-full max-w-lg p-6 shadow-xl max-h-[80vh] flex flex-col">
            <div className="flex items-center justify-between mb-3">
              <h3 className="font-display font-bold text-lg">Activity — {activityUser.full_name}</h3>
              <button onClick={() => setActivityUser(null)}>
                <X className="w-5 h-5" />
              </button>
            </div>
            <div className="overflow-y-auto divide-y divide-slate-100 text-xs">
              {activityUser.activity.map((a) => (
                <div key={a.id} className="py-2.5">
                  <div className="font-semibold text-[#071F38]">{a.action}</div>
                  <div className="text-slate-500">
                    {new Date(a.occurred_at).toLocaleString()} · {a.entity_type}
                  </div>
                </div>
              ))}
              {activityUser.activity.length === 0 && (
                <div className="py-8 text-center text-slate-400">No audit events recorded yet.</div>
              )}
            </div>
          </div>
        </div>
      )}
    </DashboardLayout>
  );
}
