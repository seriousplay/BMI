import React, { useState, useCallback, useMemo } from 'react';
import { 
  Drawer,
  Button,
  Space,
  Divider,
  Checkbox,
  Radio,
  Select,
  Input,
  DatePicker,
  Slider,
  Tag,
  Typography,
  Collapse,
  Badge,
} from 'antd';
import { 
  FilterOutlined,
  ClearOutlined,
  SearchOutlined,
  CalendarOutlined,
} from '@ant-design/icons';
import type { CheckboxOptionType } from 'antd/es/checkbox';
import type { RadioOptionType } from 'antd/es/radio';

const { Text } = Typography;
const { Panel } = Collapse;
const { RangePicker } = DatePicker;

interface FilterOption {
  label: string;
  value: any;
  count?: number;
}

interface FilterConfig {
  key: string;
  title: string;
  type: 'checkbox' | 'radio' | 'select' | 'input' | 'dateRange' | 'slider';
  options?: FilterOption[];
  placeholder?: string;
  multiple?: boolean;
  min?: number;
  max?: number;
  step?: number;
  defaultValue?: any;
  searchable?: boolean;
  collapsible?: boolean;
  defaultExpanded?: boolean;
}

interface FilterPanelProps {
  visible: boolean;
  onClose: () => void;
  filters: FilterConfig[];
  values: Record<string, any>;
  onChange: (key: string, value: any) => void;
  onApply: (values: Record<string, any>) => void;
  onReset: () => void;
  title?: string;
  placement?: 'top' | 'right' | 'bottom' | 'left';
  width?: number | string;
  className?: string;
  showApplyButton?: boolean;
  showResetButton?: boolean;
  applyText?: string;
  resetText?: string;
  activeFiltersCount?: number;
}

const FilterPanel: React.FC<FilterPanelProps> = ({
  visible,
  onClose,
  filters,
  values,
  onChange,
  onApply,
  onReset,
  title = '筛选条件',
  placement = 'right',
  width = 360,
  className,
  showApplyButton = true,
  showResetButton = true,
  applyText = '应用筛选',
  resetText = '重置',
  activeFiltersCount = 0,
}) => {
  const [searchValues, setSearchValues] = useState<Record<string, string>>({});

  // 处理筛选值变化
  const handleChange = useCallback((key: string, value: any) => {
    onChange(key, value);
  }, [onChange]);

  // 处理搜索选项
  const handleSearchOption = useCallback((key: string, searchText: string) => {
    setSearchValues(prev => ({
      ...prev,
      [key]: searchText,
    }));
  }, []);

  // 获取过滤后的选项
  const getFilteredOptions = useCallback((filter: FilterConfig): FilterOption[] => {
    if (!filter.options) return [];
    
    const searchText = searchValues[filter.key];
    if (!searchText) return filter.options;
    
    return filter.options.filter(option =>
      option.label.toLowerCase().includes(searchText.toLowerCase())
    );
  }, [searchValues]);

  // 渲染不同类型的筛选器
  const renderFilter = useCallback((filter: FilterConfig) => {
    const currentValue = values[filter.key];
    const filteredOptions = getFilteredOptions(filter);

    const content = (() => {
      switch (filter.type) {
        case 'checkbox':
          return (
            <div className="space-y-2">
              {filter.searchable && (
                <Input
                  size="small"
                  placeholder={`搜索${filter.title}...`}
                  prefix={<SearchOutlined />}
                  onChange={e => handleSearchOption(filter.key, e.target.value)}
                  className="mb-2"
                />
              )}
              <Checkbox.Group
                value={currentValue || []}
                onChange={value => handleChange(filter.key, value)}
                className="flex flex-col space-y-1"
              >
                {filteredOptions.map(option => (
                  <Checkbox key={option.value} value={option.value}>
                    <div className="flex items-center justify-between w-full">
                      <span>{option.label}</span>
                      {option.count !== undefined && (
                        <Badge
                          count={option.count}
                          size="small"
                          style={{ backgroundColor: '#f0f0f0', color: '#999' }}
                        />
                      )}
                    </div>
                  </Checkbox>
                ))}
              </Checkbox.Group>
            </div>
          );

        case 'radio':
          return (
            <div className="space-y-2">
              {filter.searchable && (
                <Input
                  size="small"
                  placeholder={`搜索${filter.title}...`}
                  prefix={<SearchOutlined />}
                  onChange={e => handleSearchOption(filter.key, e.target.value)}
                  className="mb-2"
                />
              )}
              <Radio.Group
                value={currentValue}
                onChange={e => handleChange(filter.key, e.target.value)}
                className="flex flex-col space-y-1"
              >
                {filteredOptions.map(option => (
                  <Radio key={option.value} value={option.value}>
                    <div className="flex items-center justify-between w-full">
                      <span>{option.label}</span>
                      {option.count !== undefined && (
                        <Badge
                          count={option.count}
                          size="small"
                          style={{ backgroundColor: '#f0f0f0', color: '#999' }}
                        />
                      )}
                    </div>
                  </Radio>
                ))}
              </Radio.Group>
            </div>
          );

        case 'select':
          return (
            <Select
              mode={filter.multiple ? 'multiple' : undefined}
              placeholder={filter.placeholder || `请选择${filter.title}`}
              value={currentValue}
              onChange={value => handleChange(filter.key, value)}
              className="w-full"
              showSearch={filter.searchable}
              allowClear
            >
              {filteredOptions.map(option => (
                <Select.Option key={option.value} value={option.value}>
                  <div className="flex items-center justify-between">
                    <span>{option.label}</span>
                    {option.count !== undefined && (
                      <span className="text-gray-400 text-xs ml-2">
                        ({option.count})
                      </span>
                    )}
                  </div>
                </Select.Option>
              ))}
            </Select>
          );

        case 'input':
          return (
            <Input
              placeholder={filter.placeholder || `请输入${filter.title}`}
              value={currentValue}
              onChange={e => handleChange(filter.key, e.target.value)}
              allowClear
            />
          );

        case 'dateRange':
          return (
            <RangePicker
              value={currentValue}
              onChange={value => handleChange(filter.key, value)}
              className="w-full"
              placeholder={['开始日期', '结束日期']}
            />
          );

        case 'slider':
          return (
            <div className="px-2">
              <Slider
                range
                min={filter.min || 0}
                max={filter.max || 100}
                step={filter.step || 1}
                value={currentValue || [filter.min || 0, filter.max || 100]}
                onChange={value => handleChange(filter.key, value)}
                tooltip={{ formatter: (value) => `${value}` }}
              />
              <div className="flex justify-between text-xs text-gray-500 mt-1">
                <span>{filter.min || 0}</span>
                <span>{filter.max || 100}</span>
              </div>
            </div>
          );

        default:
          return null;
      }
    })();

    if (filter.collapsible) {
      return (
        <Collapse
          defaultActiveKey={filter.defaultExpanded ? [filter.key] : []}
          ghost
          size="small"
        >
          <Panel header={filter.title} key={filter.key}>
            {content}
          </Panel>
        </Collapse>
      );
    }

    return (
      <div className="space-y-3">
        <Text strong>{filter.title}</Text>
        {content}
      </div>
    );
  }, [values, getFilteredOptions, handleChange, handleSearchOption]);

  // 计算已选择的筛选条件
  const selectedFilters = useMemo(() => {
    const selected: Array<{ key: string; label: string; value: string }> = [];
    
    filters.forEach(filter => {
      const value = values[filter.key];
      if (!value) return;
      
      if (Array.isArray(value) && value.length > 0) {
        value.forEach(v => {
          const option = filter.options?.find(opt => opt.value === v);
          if (option) {
            selected.push({
              key: filter.key,
              label: filter.title,
              value: option.label,
            });
          }
        });
      } else if (value !== undefined && value !== null && value !== '') {
        let displayValue = value;
        if (filter.type === 'dateRange' && Array.isArray(value)) {
          displayValue = `${value[0]?.format('YYYY-MM-DD')} 至 ${value[1]?.format('YYYY-MM-DD')}`;
        } else if (filter.type === 'slider' && Array.isArray(value)) {
          displayValue = `${value[0]} - ${value[1]}`;
        } else {
          const option = filter.options?.find(opt => opt.value === value);
          displayValue = option?.label || value;
        }
        
        selected.push({
          key: filter.key,
          label: filter.title,
          value: displayValue,
        });
      }
    });
    
    return selected;
  }, [filters, values]);

  // 移除单个筛选条件
  const removeFilter = useCallback((filterKey: string, filterValue?: string) => {
    const currentValue = values[filterKey];
    
    if (Array.isArray(currentValue)) {
      const newValue = currentValue.filter(v => {
        const option = filters.find(f => f.key === filterKey)?.options?.find(opt => opt.value === v);
        return option?.label !== filterValue;
      });
      handleChange(filterKey, newValue.length > 0 ? newValue : undefined);
    } else {
      handleChange(filterKey, undefined);
    }
  }, [values, filters, handleChange]);

  return (
    <Drawer
      title={
        <div className="flex items-center justify-between">
          <span>{title}</span>
          {activeFiltersCount > 0 && (
            <Badge count={activeFiltersCount} size="small" />
          )}
        </div>
      }
      placement={placement}
      width={width}
      onClose={onClose}
      visible={visible}
      className={className}
      footer={
        <div className="flex items-center justify-between">
          <div>
            {showResetButton && (
              <Button
                icon={<ClearOutlined />}
                onClick={onReset}
                disabled={selectedFilters.length === 0}
              >
                {resetText}
              </Button>
            )}
          </div>
          <div>
            {showApplyButton && (
              <Button
                type="primary"
                icon={<FilterOutlined />}
                onClick={() => onApply(values)}
              >
                {applyText}
              </Button>
            )}
          </div>
        </div>
      }
    >
      <div className="space-y-6">
        {/* 已选择的筛选条件 */}
        {selectedFilters.length > 0 && (
          <div>
            <Text strong className="block mb-2">已选择的条件:</Text>
            <div className="flex flex-wrap gap-1">
              {selectedFilters.map((selected, index) => (
                <Tag
                  key={`${selected.key}-${selected.value}-${index}`}
                  closable
                  onClose={() => removeFilter(selected.key, selected.value)}
                  className="mb-1"
                >
                  {selected.label}: {selected.value}
                </Tag>
              ))}
            </div>
            <Divider />
          </div>
        )}

        {/* 筛选器列表 */}
        {filters.map((filter, index) => (
          <div key={filter.key}>
            {renderFilter(filter)}
            {index < filters.length - 1 && <Divider />}
          </div>
        ))}
      </div>
    </Drawer>
  );
};

export default FilterPanel;