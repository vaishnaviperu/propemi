import { useEffect, useState } from 'react';
import { get, post, put, del } from '../services/api';
import Modal from './Modal';

export default function CrudTable({ title, path, fields, edit = true, remove = true }) {
  const [rows, setRows] = useState([]);
  const [open, setOpen] = useState(false);
  const [form, setForm] = useState({});
  const [editing, setEditing] = useState(null);
  const [msg, setMsg] = useState('');

  const load = async () => {
    try {
      const data = await get(path);
      setRows(Array.isArray(data) ? data : []);
      setMsg('');
    } catch (e) {
      setMsg(e.message);
    }
  };

  useEffect(() => {
    load();
  }, [path]);

  const save = async () => {
    try {
      if (editing) await put(`${path}/${editing}`, form);
      else await post(path, form);
      setOpen(false);
      setForm({});
      setEditing(null);
      await load();
    } catch (e) {
      setMsg(e.message);
    }
  };

  const doDel = async (id) => {
    if (!id) return alert('Missing record id');
    if (confirm('Delete this record?')) {
      try {
        await del(`${path}/${id}`);
        await load();
      } catch (e) {
        setMsg(e.message);
      }
    }
  };

  const keys = rows[0] ? Object.keys(rows[0]) : fields;
  const idKey = keys.find((k) => k.endsWith('_id'));

  return (
    <>
      <div className="toolbar">
        <h1>{title}</h1>
        <button className="btn" onClick={() => { setForm({}); setEditing(null); setOpen(true); }}>
          Add {title}
        </button>
      </div>

      {msg && <p className="error">{msg}</p>}

      <table className="table">
        <thead>
          <tr>
            {keys.map((k) => <th key={k}>{k}</th>)}
            <th key="actions">Actions</th>
          </tr>
        </thead>
        <tbody>
          {rows.map((r, index) => {
            const id = idKey ? r[idKey] : index;
            return (
              <tr key={id ?? index}>
                {keys.map((k) => <td key={`${id ?? index}-${k}`}>{String(r[k] ?? '')}</td>)}
                <td className="actions" key={`${id ?? index}-actions`}>
                  {edit && <button className="btn gray" onClick={() => { setForm(r); setEditing(id); setOpen(true); }}>Edit</button>}
                  {remove && <button className="btn red" onClick={() => doDel(id)}>Delete</button>}
                </td>
              </tr>
            );
          })}
        </tbody>
      </table>

      {open && (
        <Modal title={editing ? 'Edit' : 'Add'} onClose={() => setOpen(false)}>
          <div className="formGrid">
            {fields.map((f) => (
              <input
                key={f}
                className="input"
                placeholder={f}
                value={form[f] || ''}
                onChange={(e) => setForm({ ...form, [f]: e.target.value })}
              />
            ))}
          </div>
          <button className="btn" onClick={save}>Save</button>
        </Modal>
      )}
    </>
  );
}
