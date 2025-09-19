import React, { useState, useCallback, useMemo } from 'react';
import { Input, AutoComplete, Space, Button } from 'antd';
import { SearchOutlined, CloseOutlined, FilterOutlined } from '@ant-design/icons';
import { debounce } from 'lodash-es';

interface SearchOption {
  value: string;
  label: string;
  category?: string;
}

interface SearchInputProps {
  placeholder?: string;
  value?: string;
  defaultValue?: string;
  onSearch?: (value: string) => void;
  onChange?: (value: string) => void;
  onClear?: () => void;
  showFilter?: boolean;
  onFilterClick?: () => void;
  filterActive?: boolean;
  options?: SearchOption[];
  loading?: boolean;
  disabled?: boolean;
  allowClear?: boolean;
  size?: 'small' | 'middle' | 'large';
  className?: string;
  debounceMs?: number;
  maxLength?: number;
}

const SearchInput: React.FC<SearchInputProps> = ({
  placeholder = '搜索...',
  value,
  defaultValue,
  onSearch,
  onChange,
  onClear,
  showFilter = false,
  onFilterClick,
  filterActive = false,
  options = [],
  loading = false,
  disabled = false,
  allowClear = true,
  size = 'middle',
  className,
  debounceMs = 300,
  maxLength,
}) => {
  const [searchValue, setSearchValue] = useState(defaultValue || '');
  const [isComposing, setIsComposing] = useState(false);

  // 防抖搜索
  const debouncedSearch = useMemo(
    () => debounce((searchText: string) => {
      onSearch?.(searchText);
    }, debounceMs),
    [onSearch, debounceMs]
  );

  // 处理搜索值变化
  const handleChange = useCallback((searchText: string) => {
    setSearchValue(searchText);
    onChange?.(searchText);
    
    if (!isComposing) {
      debouncedSearch(searchText);
    }
  }, [onChange, debouncedSearch, isComposing]);

  // 处理搜索按钮点击
  const handleSearch = useCallback((searchText: string) => {
    onSearch?.(searchText);
  }, [onSearch]);

  // 处理清除
  const handleClear = useCallback(() => {
    setSearchValue('');
    onClear?.();
    onSearch?.('');
  }, [onClear, onSearch]);

  // 处理输入法组合开始
  const handleCompositionStart = useCallback(() => {
    setIsComposing(true);
  }, []);

  // 处理输入法组合结束
  const handleCompositionEnd = useCallback((e: React.CompositionEvent<HTMLInputElement>) => {
    setIsComposing(false);
    const searchText = (e.target as HTMLInputElement).value;
    debouncedSearch(searchText);
  }, [debouncedSearch]);

  // 处理选项选择
  const handleSelect = useCallback((selectedValue: string) => {
    setSearchValue(selectedValue);
    onSearch?.(selectedValue);
  }, [onSearch]);

  // 处理按键事件
  const handleKeyDown = useCallback((e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !isComposing) {
      e.preventDefault();
      onSearch?.(searchValue);
    }
    if (e.key === 'Escape') {
      handleClear();
    }
  }, [searchValue, onSearch, handleClear, isComposing]);

  // 格式化选项
  const formattedOptions = useMemo(() => {
    if (!options.length) return [];

    // 按类别分组
    const groupedOptions = options.reduce((acc, option) => {
      const category = option.category || '搜索建议';
      if (!acc[category]) {
        acc[category] = [];
      }
      acc[category].push(option);
      return acc;
    }, {} as Record<string, SearchOption[]>);

    // 转换为AutoComplete需要的格式
    return Object.entries(groupedOptions).map(([category, categoryOptions]) => ({
      label: category,
      options: categoryOptions.map(option => ({
        value: option.value,
        label: option.label,
      })),
    }));
  }, [options]);

  const currentValue = value !== undefined ? value : searchValue;

  return (
    <div className={`flex items-center space-x-2 ${className || ''}`}>
      <AutoComplete
        className="flex-1"
        options={formattedOptions}
        onSelect={handleSelect}
        value={currentValue}
        onChange={handleChange}
        placeholder={placeholder}
        disabled={disabled}
        size={size}
        popupMatchSelectWidth={true}
        notFoundContent={loading ? '搜索中...' : '暂无搜索建议'}
      >
        <Input
          prefix={<SearchOutlined className="text-gray-400" />}
          suffix={
            allowClear && currentValue ? (
              <Button
                type="text"
                size="small"
                icon={<CloseOutlined />}
                onClick={handleClear}
                className="flex items-center justify-center w-4 h-4"
                style={{ minWidth: 'auto', padding: 0 }}
              />
            ) : null
          }
          onPressEnter={(e) => handleSearch((e.target as HTMLInputElement).value)}
          onCompositionStart={handleCompositionStart}
          onCompositionEnd={handleCompositionEnd}
          onKeyDown={handleKeyDown}
          maxLength={maxLength}
          loading={loading}
        />
      </AutoComplete>

      {showFilter && (
        <Button
          type={filterActive ? 'primary' : 'default'}
          icon={<FilterOutlined />}
          onClick={onFilterClick}
          size={size}
          className="flex items-center justify-center"
        >
          筛选
        </Button>
      )}
    </div>
  );
};

export default SearchInput;