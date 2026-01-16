
import React, { useState } from 'react';
import { supabase } from '../supabaseClient';
import Logo from './Logo';
import { Loader2, Mail, Lock, ArrowRight } from 'lucide-react';

const AuthView: React.FC = () => {
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [loading, setLoading] = useState(false);
  const [isSignUp, setIsSignUp] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const handleAuth = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      if (isSignUp) {
        const { error } = await supabase.auth.signUp({ email, password });
        if (error) throw error;
        alert("注册成功！请检查邮箱完成验证。");
      } else {
        const { error } = await supabase.auth.signInWithPassword({ email, password });
        if (error) throw error;
      }
    } catch (err: any) {
      setError(err.message || "认证失败");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen paper-texture flex items-center justify-center p-4">
      <div className="w-full max-w-md bg-white/80 backdrop-blur-md p-10 rounded-sm shadow-glass border border-ink-800/5 animate-fade-in-up">
        <div className="text-center mb-10">
          <div className="flex justify-center mb-6">
             <Logo size={80} className="animate-float" />
          </div>
          <h1 className="text-3xl font-serif font-black text-ink-900 tracking-[0.2em] mb-2">天道决策</h1>
          <p className="font-display text-[10px] text-seal-red font-bold tracking-[0.4em] uppercase">Identity Verification</p>
        </div>

        <form onSubmit={handleAuth} className="space-y-6">
          <div className="space-y-4">
            <div className="relative group">
               <Mail className="absolute left-4 top-3.5 text-ink-800/30 group-focus-within:text-seal-red transition-colors" size={18} />
               <input 
                 type="email" 
                 placeholder="Email Address" 
                 value={email}
                 onChange={(e) => setEmail(e.target.value)}
                 className="w-full pl-12 pr-4 py-3 bg-paper-100 border border-ink-800/10 rounded-sm font-serif outline-none focus:border-seal-red focus:shadow-sm transition-all placeholder:text-ink-800/20"
                 required
               />
            </div>
            <div className="relative group">
               <Lock className="absolute left-4 top-3.5 text-ink-800/30 group-focus-within:text-seal-red transition-colors" size={18} />
               <input 
                 type="password" 
                 placeholder="Password" 
                 value={password}
                 onChange={(e) => setPassword(e.target.value)}
                 className="w-full pl-12 pr-4 py-3 bg-paper-100 border border-ink-800/10 rounded-sm font-serif outline-none focus:border-seal-red focus:shadow-sm transition-all placeholder:text-ink-800/20"
                 required
               />
            </div>
          </div>

          {error && (
            <div className="text-xs text-seal-red bg-seal-red/5 p-2 text-center border border-seal-red/10">
              {error}
            </div>
          )}

          <button 
            disabled={loading}
            className="w-full py-4 bg-ink-900 text-paper-50 font-display font-bold text-sm tracking-[0.3em] uppercase hover:bg-seal-red transition-colors flex items-center justify-center gap-2 disabled:opacity-50"
          >
            {loading ? <Loader2 className="animate-spin" size={18} /> : (
              <>
                {isSignUp ? 'Sign Up' : 'Sign In'} <ArrowRight size={16} />
              </>
            )}
          </button>
        </form>

        <div className="mt-8 text-center">
          <button 
            onClick={() => { setIsSignUp(!isSignUp); setError(null); }}
            className="text-xs font-serif text-ink-800/50 hover:text-ink-900 underline underline-offset-4"
          >
            {isSignUp ? "已有账号？点击登录" : "新用户？创建账号"}
          </button>
        </div>
      </div>
    </div>
  );
};

export default AuthView;
