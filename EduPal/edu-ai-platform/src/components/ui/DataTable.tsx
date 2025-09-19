import React, { useState, useMemo } from 'react';
import { 
  Table, 
  Space, 
  Button, 
  Input, 
  Select, 
  Tooltip, 
  Dropdown,
  Checkbox,
  Typography,
  Tag,
} from 'antd';
import { 
  SearchOutlined,
  FilterOutlined,
  DownloadOutlined,
  ReloadOutlined,
  EyeOutlined,
  EditOutlined,
  DeleteOutlined,
  MoreOutlined,
} from '@ant-design/icons';
import type { TableProps, ColumnsType } from 'antd/es/table';

const { Text } = Typography;

interface FilterOption {
  label: string;
  value: any;
}

interface ColumnConfig {
  key: string;
  title: string;
  dataIndex: string;
  width?: number;
  fixed?: 'left' | 'right';
  sortable?: boolean;
  filterable?: boolean;
  filterOptions?: FilterOption[];
  render?: (value: any, record: any, index: number) => React.ReactNode;
  ellipsis?: boolean;
}

interface ActionButton {
  key: string;
  label: string;
  icon?: React.ReactNode;
  type?: 'default' | 'primary' | 'dashed' | 'link' | 'text';
  danger?: boolean;
  disabled?: (record: any) => boolean;
  visible?: (record: any) => boolean;
  onClick: (record: any, index: number) => void;
}

interface DataTableProps extends Omit<TableProps<any>, 'columns' | 'dataSource'> {
  data: any[];
  columns: ColumnConfig[];
  actions?: ActionButton[];
  moreActions?: ActionButton[];
  showSelection?: boolean;
  showSearch?: boolean;
  showFilter?: boolean;
  showRefresh?: boolean;
  showExport?: boolean;
  searchPlaceholder?: string;
  onSearch?: (searchText: string) => void;
  onFilter?: (filters: Record<string, any>) => void;
  onRefresh?: () => void;
  onExport?: (selectedRows: any[]) => void;
  onSelectionChange?: (selectedRowKeys: React.Key[], selectedRows: any[]) => void;
  selectedRowKeys?: React.Key[];
  emptyText?: React.ReactNode;
  className?: string;
}

const DataTable: React.FC<DataTableProps> = ({
  data,
  columns,
  actions = [],
  moreActions = [],
  showSelection = false,
  showSearch = true,
  showFilter = false,
  showRefresh = true,
  showExport = false,
  searchPlaceholder = '搜索表格数据...',
  onSearch,
  onFilter,
  onRefresh,
  onExport,
  onSelectionChange,
  selectedRowKeys = [],
  emptyText,
  className,
  ...tableProps
}) => {
  const [searchText, setSearchText] = useState('');
  const [filters, setFilters] = useState<Record<string, any>>({});

  // 生成表格列配置
  const tableColumns = useMemo(() => {
    const cols: ColumnsType<any> = columns.map(col => ({
      key: col.key,
      title: col.title,
      dataIndex: col.dataIndex,
      width: col.width,
      fixed: col.fixed,
      sorter: col.sortable,
      ellipsis: col.ellipsis,
      filters: col.filterable ? col.filterOptions?.map(option => ({
        text: option.label,
        value: option.value,
      })) : undefined,
      onFilter: col.filterable ? (value, record) => {
        const fieldValue = record[col.dataIndex];
        if (typeof fieldValue === 'string') {
          return fieldValue.includes(value as string);
        }
        return fieldValue === value;
      } : undefined,
      render: col.render || ((value, record, index) => {
        if (value === null || value === undefined) {
          return <Text type="secondary">-</Text>;
        }
        if (typeof value === 'boolean') {
          return <Tag color={value ? 'success' : 'default'}>{value ? '是' : '否'}</Tag>;
        }
        if (Array.isArray(value)) {
          return (
            <Space wrap>
              {value.map((item, idx) => (
                <Tag key={idx}>{item}</Tag>
              ))}
            </Space>
          );
        }
        return value;
      }),
    }));

    // 添加操作列
    if (actions.length > 0 || moreActions.length > 0) {
      cols.push({
        key: 'actions',
        title: '操作',
        width: Math.max(actions.length * 80, 120),
        fixed: 'right',
        render: (_, record, index) => {
          const visibleActions = actions.filter(action => 
            action.visible ? action.visible(record) : true
          );
          
          const visibleMoreActions = moreActions.filter(action =>
            action.visible ? action.visible(record) : true
          );

          return (
            <Space size="small">
              {visibleActions.map(action => (
                <Tooltip key={action.key} title={action.label}>
                  <Button
                    type={action.type || 'text'}
                    size="small"
                    icon={action.icon}
                    danger={action.danger}
                    disabled={action.disabled ? action.disabled(record) : false}
                    onClick={() => action.onClick(record, index)}
                  >
                    {action.label}
                  </Button>
                </Tooltip>
              ))}
              
              {visibleMoreActions.length > 0 && (
                <Dropdown
                  menu={{
                    items: visibleMoreActions.map(action => ({
                      key: action.key,
                      label: action.label,
                      icon: action.icon,
                      danger: action.danger,
                      disabled: action.disabled ? action.disabled(record) : false,
                      onClick: () => action.onClick(record, index),
                    })),
                  }}
                  trigger={['click']}
                >
                  <Button type="text" size="small" icon={<MoreOutlined />} />
                </Dropdown>
              )}
            </Space>
          );
        },
      });
    }

    return cols;
  }, [columns, actions, moreActions]);

  // 处理搜索
  const handleSearch = (value: string) => {
    setSearchText(value);
    onSearch?.(value);
  };

  // 处理筛选
  const handleFilter = () => {
    onFilter?.(filters);
  };

  // 处理导出
  const handleExport = () => {
    const selectedData = data.filter((_, index) => 
      selectedRowKeys.includes(index) || selectedRowKeys.length === 0
    );
    onExport?.(selectedData);
  };

  // 选择配置
  const rowSelection = showSelection ? {
    selectedRowKeys,
    onChange: onSelectionChange,
    getCheckboxProps: (record: any) => ({
      disabled: record.disabled,
    }),
  } : undefined;

  return (
    <div className={`space-y-4 ${className || ''}`}>
      {/* 工具栏 */}
      {(showSearch || showFilter || showRefresh || showExport) && (
        <div className="flex items-center justify-between">
          <div className="flex items-center space-x-3">
            {showSearch && (
              <Input.Search
                placeholder={searchPlaceholder}
                allowClear
                style={{ width: 300 }}
                onSearch={handleSearch}
                onChange={e => setSearchText(e.target.value)}
              />
            )}
            
            {showFilter && (
              <Button 
                icon={<FilterOutlined />} 
                onClick={handleFilter}
              >
                筛选
              </Button>
            )}
          </div>
          
          <div className="flex items-center space-x-2">
            {showRefresh && (
              <Tooltip title="刷新数据">
                <Button 
                  icon={<ReloadOutlined />} 
                  onClick={onRefresh}
                />
              </Tooltip>
            )}
            
            {showExport && (
              <Button 
                icon={<DownloadOutlined />}
                onClick={handleExport}
                disabled={showSelection && selectedRowKeys.length === 0}
              >
                导出数据
              </Button>
            )}
          </div>
        </div>
      )}

      {/* 选择信息 */}
      {showSelection && selectedRowKeys.length > 0 && (
        <div className="flex items-center justify-between bg-blue-50 px-4 py-2 rounded">
          <span>已选择 {selectedRowKeys.length} 项</span>
          <Button 
            type="link" 
            size="small"
            onClick={() => onSelectionChange?.([], [])}
          >
            清除选择
          </Button>
        </div>
      )}

      {/* 数据表格 */}
      <Table
        columns={tableColumns}
        dataSource={data}
        rowSelection={rowSelection}
        scroll={{ x: 'max-content' }}
        locale={{
          emptyText: emptyText || '暂无数据',
        }}
        {...tableProps}
      />
    </div>
  );
};

export default DataTable;