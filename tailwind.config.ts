import type { Config } from 'tailwindcss';
const config: Config = { content: ['./app/**/*.{js,ts,jsx,tsx,mdx}','./components/**/*.{js,ts,jsx,tsx,mdx}'], theme: { extend: { colors: { ink:'#0b1020', panel:'#111a2e', line:'#24314a', mint:'#9ee6c2', gold:'#f2b84b' }, boxShadow: { glow:'0 0 40px rgba(158,230,194,.10)' } } }, plugins: [] };
export default config;
