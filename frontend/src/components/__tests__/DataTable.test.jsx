import { render, screen, fireEvent } from '@testing-library/react';
import { describe, it, expect, vi } from 'vitest';
import DataTable from '../DataTable';

describe('DataTable Component', () => {
  const columns = [
    { key: 'name', label: 'Name' },
    { key: 'age', label: 'Age', render: (row) => `${row.age} años` }
  ];

  const data = [
    { id: 1, name: 'Alice', age: 25 },
    { id: 2, name: 'Bob', age: 30 }
  ];

  it('renders table headers and data correctly', () => {
    render(<DataTable columns={columns} data={data} />);

    expect(screen.getByText('Name')).toBeInTheDocument();
    expect(screen.getByText('Age')).toBeInTheDocument();
    expect(screen.getByText('Alice')).toBeInTheDocument();
    expect(screen.getByText('30 años')).toBeInTheDocument(); // Custom render function check
  });

  it('renders loading spinner when loading is true', () => {
    render(<DataTable columns={columns} data={data} loading={true} />);

    expect(screen.getByText('Cargando...')).toBeInTheDocument();
    expect(screen.queryByText('Alice')).not.toBeInTheDocument();
  });

  it('renders empty message when data is empty', () => {
    render(<DataTable columns={columns} data={[]} emptyMsg="No members found" />);

    expect(screen.getByText('No members found')).toBeInTheDocument();
  });

  it('renders action buttons and calls handler when clicked', () => {
    const handleEdit = vi.fn();
    const actions = (row) => (
      <button onClick={() => handleEdit(row)}>Edit</button>
    );

    render(<DataTable columns={columns} data={data} actions={actions} />);

    const buttons = screen.getAllByRole('button', { name: 'Edit' });
    expect(buttons).toHaveLength(2);

    fireEvent.click(buttons[0]);
    expect(handleEdit).toHaveBeenCalledWith(data[0]);
  });
});
