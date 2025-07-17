export default function Dashboard({ role }) {
  return (
    <div>
      {role === "user" && <div>User Dashboard</div>}
      {role === "agent" && <div>Agent Dashboard</div>}
      {role === "admin" && <div>Admin Dashboard</div>}
    </div>
  );
}
