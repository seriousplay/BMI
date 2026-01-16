/**
 * 能量节点存储服务
 * 管理用户的能量感知节点
 */

import { supabase } from '../supabaseClient';
import { EnergyNode } from '../types';

/**
 * 获取所有能量节点
 */
export const getEnergyNodes = async (): Promise<EnergyNode[]> => {
  try {
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) return [];

    const { data, error } = await supabase
      .from('energy_nodes')
      .select('*')
      .eq('user_id', user.id)
      .order('year', { ascending: true });

    if (error) throw error;
    return data || [];
  } catch (e) {
    console.error('Get energy nodes error', e);
    return [];
  }
};

/**
 * 保存能量节点
 */
export const saveEnergyNode = async (node: Partial<EnergyNode>): Promise<EnergyNode | null> => {
  try {
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) return null;

    const now = Date.now();

    const { data, error } = await supabase
      .from('energy_nodes')
      .upsert({
        id: node.id,
        user_id: user.id,
        year: node.year,
        age: node.age,
        title: node.title,
        description: node.description,
        energy_score: node.energyScore,
        category: node.category,
        created_at: node.createdAt || now,
        updated_at: now
      })
      .select()
      .single();

    if (error) throw error;
    
    return {
      id: data.id,
      year: data.year,
      age: data.age,
      title: data.title,
      description: data.description,
      energyScore: data.energy_score,
      category: data.category,
      createdAt: new Date(data.created_at).getTime(),
      updatedAt: new Date(data.updated_at).getTime()
    };
  } catch (e) {
    console.error('Save energy node error', e);
    return null;
  }
};

/**
 * 删除能量节点
 */
export const deleteEnergyNode = async (id: string): Promise<boolean> => {
  try {
    const { error } = await supabase
      .from('energy_nodes')
      .delete()
      .eq('id', id);

    if (error) throw error;
    return true;
  } catch (e) {
    console.error('Delete energy node error', e);
    return false;
  }
};

/**
 * 批量保存能量节点
 */
export const saveEnergyNodes = async (nodes: Partial<EnergyNode>[]): Promise<EnergyNode[]> => {
  try {
    const { data: { user } } = await supabase.auth.getUser();
    if (!user) return [];

    const now = Date.now();
    const records = nodes.map(node => ({
      id: node.id,
      user_id: user.id,
      year: node.year,
      age: node.age,
      title: node.title,
      description: node.description,
      energy_score: node.energyScore,
      category: node.category,
      created_at: node.createdAt || now,
      updated_at: now
    }));

    const { data, error } = await supabase
      .from('energy_nodes')
      .upsert(records)
      .select();

    if (error) throw error;
    
    return (data || []).map(d => ({
      id: d.id,
      year: d.year,
      age: d.age,
      title: d.title,
      description: d.description,
      energyScore: d.energy_score,
      category: d.category,
      createdAt: new Date(d.created_at).getTime(),
      updatedAt: new Date(d.updated_at).getTime()
    }));
  } catch (e) {
    console.error('Save energy nodes error', e);
    return [];
  }
};
