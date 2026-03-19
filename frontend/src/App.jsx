import React, { useState, useEffect, useRef } from 'react'
import { motion, AnimatePresence } from 'framer-motion'
import * as LucideIcons from 'lucide-react'
import axios from 'axios'
import { 
  BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, 
  AreaChart, Area
} from 'recharts'

// --- Visual Tokens & Styling ---
const COLORS = {
  bg: '#020617',
  glass: 'rgba(30, 41, 59, 0.4)',
  accent: '#3b82f6',
  critical: '#ef4444',
  high: '#f97316',
  medium: '#f59e0b',
  low: '#10b981',
  text: '#f8fafc'
}

const getRiskColor = (level) => {
    const l = String(level).toUpperCase()
    if (l.includes('CRITICAL')) return COLORS.critical;
    if (l.includes('HIGH')) return COLORS.high;
    if (l.includes('MEDIUM')) return COLORS.medium;
    if (l.includes('LOW') || l.includes('BENIGN')) return COLORS.low;
    return '#64748b';
}

// --- Components ---

const Icon = ({ name, className }) => {
  const IconComponent = LucideIcons[name] || LucideIcons.Shield
  return <IconComponent className={className} />
}

const IntelligencePanel = ({ metadata, confidence, metrics, mobile = false }) => {
    if (!metadata && !mobile) return (
        <div className="flex-1 flex flex-col items-center justify-center text-slate-700 opacity-40">
            <Icon name="Activity" className="w-16 h-16 mb-6 animate-pulse" />
            <span className="text-[10px] font-black uppercase tracking-[0.3em]">Awaiting Data...</span>
        </div>
    )
    
    if (!metadata) return <div className="p-10 text-center text-[10px] font-black uppercase text-slate-700 tracking-widest">Target Analysis Empty</div>

    const ml = metadata.ml || {}
    const tools = metadata.tools || {}

    return (
        <div className={`space-y-6 ${mobile ? 'p-6' : 'animate-in fade-in slide-in-from-right-10 duration-700'}`}>
            {/* 🔴 Risk Gauge (Simplified) */}
            <div className="glass-panel p-6 sm:p-8 rounded-[2rem] sm:rounded-[2.5rem] border-white/5 bg-slate-900/40 relative">
                <div className="flex justify-between items-center mb-8">
                    <h3 className="text-[9px] font-black text-slate-500 uppercase tracking-widest font-mono">Risk Meter</h3>
                    <div className={`px-2 py-0.5 rounded-full text-[7px] font-bold text-white uppercase ${getRiskColor(ml.risk_level)} bg-opacity-20 border border-current`}>
                        {ml.risk_level || 'UNKNOWN'}
                    </div>
                </div>
                <div className="flex flex-col items-center gap-4">
                    <div className="text-3xl font-black font-mono text-white italic">{(confidence * 100).toFixed(0)}%</div>
                    <div className="h-1.5 w-full bg-slate-800 rounded-full overflow-hidden">
                        <motion.div initial={{ width: 0 }} animate={{ width: `${confidence * 100}%` }} className="h-full bg-blue-500" style={{ backgroundColor: getRiskColor(ml.risk_level) }} />
                    </div>
                </div>
            </div>

            {/* 📊 Vector explainability */}
            <div className="glass-panel p-6 sm:p-8 rounded-[2rem] sm:rounded-[2.5rem] border-white/5 bg-slate-900/40">
                 <h3 className="text-[9px] font-black text-slate-500 uppercase tracking-widest font-mono mb-6">Attribution</h3>
                 <div className="space-y-4">
                    {[
                        { label: 'Entropy', val: 78, color: COLORS.high },
                        { label: 'Urgency', val: 92, color: COLORS.critical },
                        { label: 'Regional', val: ml.region === 'india' ? 88 : 12, color: ml.region === 'india' ? COLORS.high : COLORS.low }
                    ].map((f, i) => (
                        <div key={i} className="space-y-1.5">
                            <div className="flex justify-between text-[8px] font-bold text-slate-500 uppercase"><span>{f.label}</span><span>{f.val}%</span></div>
                            <div className="h-1 w-full bg-slate-800 rounded-full overflow-hidden">
                                <motion.div initial={{ width: 0 }} animate={{ width: `${f.val}%` }} className="h-full rounded-full" style={{ backgroundColor: f.color }} />
                            </div>
                        </div>
                    ))}
                 </div>
            </div>

            {/* 🔍 Tool Signals */}
            <div className="glass-panel p-6 sm:p-8 rounded-[2rem] sm:rounded-[2.5rem] border-white/5 bg-slate-900/40">
                 <h3 className="text-[9px] font-black text-slate-500 uppercase tracking-widest font-mono mb-4">Infrastructure Probes</h3>
                 <div className="space-y-2">
                     {tools.url_analysis?.map((url, i) => (
                         <div key={i} className="flex gap-3 p-3 bg-slate-950/60 rounded-xl border border-white/5 items-center">
                             <div className={`w-8 h-8 rounded-lg flex items-center justify-center ${url.risk === 'CRITICAL' ? 'bg-red-500/10 text-red-500' : 'bg-blue-500/10 text-blue-500'}`}>
                                 <Icon name="Globe" className="w-4 h-4" />
                             </div>
                             <div className="flex-1 overflow-hidden">
                                 <div className="text-[10px] font-bold text-slate-400 truncate">{url.url}</div>
                                 <div className="text-[7px] text-slate-600 font-mono uppercase">{url.risk}</div>
                             </div>
                         </div>
                     ))}
                 </div>
            </div>
        </div>
    )
}

const MetricsView = ({ metrics }) => {
    const [confData, setConfData] = useState([])
    const [insights, setInsights] = useState("ADAPTIVE ANALYST READY...")

    useEffect(() => {
        axios.get('http://localhost:8000/api/metrics/confidence').then(res => {
            const formatted = res.data.bins.map((b, i) => ({ bin: b, count: res.data.counts[i] }))
            setConfData(formatted)
        })
        axios.get('http://localhost:8000/api/metrics/insights').then(res => setInsights(res.data.insights))
    }, [])

    if (!metrics) return null

    return (
        <div className="flex-1 overflow-y-auto p-6 sm:p-10 space-y-8 sm:space-y-12 scrollbar-hide pb-32">
             <div className="grid grid-cols-2 lg:grid-cols-4 gap-4 sm:gap-8">
                {[
                    { label: 'Analyses', value: metrics.total_predictions, icon: 'Activity', color: 'text-blue-400' },
                    { label: 'Confidence', value: (metrics.avg_confidence * 100).toFixed(0) + '%', icon: 'Zap', color: 'text-amber-400' },
                    { label: 'Uptime', value: Math.floor(metrics.uptime_seconds / 60) + 'm', icon: 'Clock', color: 'text-emerald-400' },
                    { label: 'Alerts', value: '14', icon: 'ShieldAlert', color: 'text-red-400' }
                ].map((stat, i) => (
                    <motion.div key={i} className="glass-panel p-5 sm:p-8 bg-slate-900/60 rounded-[1.5rem] sm:rounded-[2.5rem] border-white/5 shadow-xl">
                        <div className="flex items-center justify-between mb-4 sm:mb-6"><Icon name={stat.icon} className={`w-4 h-4 sm:w-6 sm:h-6 ${stat.color}`} /><div className="text-[8px] sm:text-[10px] font-black text-slate-600 uppercase tracking-widest">{stat.label}</div></div>
                        <div className="text-2xl sm:text-4xl font-black font-mono tracking-tighter text-white">{stat.value}</div>
                    </motion.div>
                ))}
             </div>

             <div className="glass-panel p-6 sm:p-12 border-blue-500/10 bg-blue-600/5 rounded-[2.5rem] sm:rounded-[4rem] shadow-2xl relative overflow-hidden">
                 <div className="flex items-center gap-4 sm:gap-6 mb-6 sm:mb-10">
                     <div className="p-3 sm:p-4 bg-blue-600 rounded-xl sm:rounded-2xl shadow-xl shadow-blue-500/40"><Icon name="Sparkles" className="w-4 h-4 sm:w-6 sm:h-6 text-white" /></div>
                     <div><h3 className="text-[12px] sm:text-[14px] font-black text-white uppercase tracking-[0.2em] italic mb-1">Autonomous Report</h3></div>
                 </div>
                 <div className="prose prose-invert max-w-none text-xs sm:text-sm text-slate-400 font-medium leading-[1.8] whitespace-pre-wrap">{insights}</div>
             </div>
        </div>
    )
}

const App = () => {
    const [view, setView] = useState('chat') // chat, dashboard, admin, analysis (mobile only)
    const [mode, setMode] = useState('analyst')
    const [metrics, setMetrics] = useState(null)
    const [messages, setMessages] = useState([{ role: 'bot', content: "SYSTEM ONLINE. V4.0 ADAPTIVE-MOBILE READY.", timestamp: new Date().toLocaleTimeString() }])
    const [inputText, setInputText] = useState('')
    const [isScanning, setIsScanning] = useState(false)
    const [activeMetadata, setActiveMetadata] = useState(null)
    const chatEndRef = useRef(null)

    useEffect(() => {
        const fetchMetrics = async () => { try { const res = await axios.get('http://localhost:8000/api/metrics'); setMetrics(res.data); } catch (err) {} }
        fetchMetrics();
        const interval = setInterval(fetchMetrics, 30000);
        return () => clearInterval(interval);
    }, [])

    useEffect(() => { if (view === 'chat') chatEndRef.current?.scrollIntoView({ behavior: "smooth" }) }, [messages, view])

    const handleAnalyze = async (e) => {
        if (e) e.preventDefault()
        if (!inputText.trim() || isScanning) return
        const userMsg = { role: 'user', content: inputText, timestamp: new Date().toLocaleTimeString() }
        setMessages(prev => [...prev, userMsg])
        const textToAnalyze = inputText
        setInputText('')
        setIsScanning(true)

        try {
            const response = await fetch('http://localhost:8000/api/analyze', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify({ content: textToAnalyze, mode, session_id: "local_user" })
            })

            const reader = response.body.getReader()
            const decoder = new TextDecoder()
            let assistantMsg = { role: 'bot', content: '', timestamp: new Date().toLocaleTimeString(), metadata: null, confidence: 0 }
            setMessages(prev => [...prev, assistantMsg])

            while (true) {
                const { value, done } = await reader.read()
                if (done) break
                const chunkStr = decoder.decode(value)
                const lines = chunkStr.split('\n')
                for (const line of lines) {
                    if (line.startsWith('data: ')) {
                        const dataStr = line.replace('data: ', '').trim()
                        if (dataStr === '[DONE]') break
                        try {
                            const data = JSON.parse(dataStr)
                            if (data.metadata) {
                                assistantMsg.metadata = data.metadata
                                assistantMsg.confidence = data.confidence
                                setActiveMetadata(data.metadata)
                            } else if (data.chunk) { assistantMsg.content += data.chunk }
                            setMessages(prev => { const updated = [...prev]; updated[updated.length - 1] = { ...assistantMsg }; return updated; })
                        } catch (err) {}
                    }
                }
            }
            setIsScanning(false)
        } catch (err) { setIsScanning(false); }
    }

    return (
        <div className="flex h-screen bg-[#020617] text-slate-100 overflow-hidden font-sans tracking-tight">
            <div className="scan-line" />
            
            {/* 🧾 Sidebar (Desktop only) */}
            <aside className="hidden lg:flex w-72 m-6 mr-0 flex-col z-10 border border-white/5 rounded-[2.5rem] bg-slate-900/40 backdrop-blur-3xl">
                 <div className="p-8 border-b border-white/5 flex items-center gap-4">
                    <div className="w-10 h-10 rounded-xl bg-blue-600 flex items-center justify-center shadow-lg"><Icon name="Shield" className="w-5 h-5 text-white" /></div>
                    <div className="text-[12px] font-black text-white uppercase italic leading-none tracking-tighter">AI SOC HUB</div>
                </div>
                <nav className="flex-1 p-6 space-y-8 overflow-y-auto scrollbar-hide">
                    <div>
                        <div className="text-[9px] font-black text-slate-600 uppercase tracking-widest mb-4 pl-2">Console</div>
                        <div className="space-y-2">
                            {[ {id: 'chat', label: 'Mission Control', icon: 'Terminal'}, {id: 'dashboard', label: 'Neural Stats', icon: 'Cpu'} ].map(v => (
                                <button key={v.id} onClick={() => setView(v.id)} className={`flex items-center gap-4 w-full p-4 rounded-2xl transition-all border ${view === v.id ? 'bg-blue-600/10 border-blue-500/30 text-white' : 'hover:bg-white/5 border-transparent text-slate-500'}`}><Icon name={v.icon} className="w-4 h-4" /><span className="font-bold text-[10px] uppercase">{v.label}</span></button>
                            ))}
                        </div>
                    </div>
                </nav>
            </aside>

            {/* 💬 Main Analysis Stage */}
            <main className="flex-1 flex flex-col h-full overflow-hidden p-3 sm:p-6 relative gap-4 sm:gap-6">
                <header className="px-6 sm:px-10 py-4 sm:py-6 border border-white/5 bg-slate-900/40 rounded-2xl sm:rounded-[2.5rem] flex items-center justify-between">
                    <div className="flex items-center gap-4">
                         <div className="w-2.5 h-2.5 rounded-full bg-emerald-500 shadow-[0_0_15px_#10b981] animate-pulse" />
                         <h2 className="text-[10px] sm:text-[12px] font-black text-slate-400 tracking-[0.4em] uppercase">{view} operational</h2>
                    </div>
                    {/* Mode switcher mobile dropdown */}
                    <select value={mode} onChange={(e) => setMode(e.target.value)} className="lg:hidden bg-slate-800 border-none rounded-xl text-[10px] font-black uppercase tracking-widest text-slate-300 py-1.5 px-3 focus:ring-1 ring-blue-500">
                        <option value="analyst">Analyst</option>
                        <option value="learning">Learning</option>
                    </select>
                </header>

                <div className="flex-1 overflow-y-auto px-2 sm:px-4 space-y-10 sm:space-y-16 scrollbar-hide pb-24">
                    {view === 'dashboard' ? <MetricsView metrics={metrics} /> : view === 'analysis' ? <IntelligencePanel metadata={activeMetadata} confidence={0.9} mobile /> : (
                        <>
                            {messages.map((msg, i) => (
                                <motion.div initial={{ opacity: 0, scale: 0.98 }} animate={{ opacity: 1, scale: 1 }} key={i} className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}>
                                    <div className={`max-w-[95%] lg:max-w-[85%] flex gap-3 sm:gap-6 ${msg.role === 'user' ? 'flex-row-reverse' : 'flex-row'}`}>
                                        <div className={`w-10 h-10 sm:w-12 sm:h-12 rounded-[1rem] flex-shrink-0 flex items-center justify-center border ${msg.role === 'user' ? 'bg-slate-800 border-slate-700' : 'bg-blue-600/20 border-blue-500/40'}`}><Icon name={msg.role === 'user' ? "User" : "Shield"} className={`w-5 h-5 sm:w-6 sm:h-6 ${msg.role === 'user' ? 'text-slate-500' : 'text-blue-500'}`} /></div>
                                        <div className="space-y-3 flex-1">
                                            <div className={`p-5 sm:p-8 rounded-[1.5rem] sm:rounded-[3rem] text-[14px] sm:text-[15px] leading-relaxed relative ${msg.role === 'user' ? 'bg-blue-600 text-white rounded-tr-none shadow-lg' : 'bg-slate-900 border border-slate-800/40 text-slate-200 rounded-tl-none font-medium shadow-2xl'}`}>
                                                <div className="whitespace-pre-wrap">{msg.content}</div>
                                                {msg.metadata?.ml && (
                                                    <div className="mt-6 p-4 rounded-xl bg-slate-950/60 border border-white/5">
                                                        <div className="flex justify-between items-center text-[9px] font-black uppercase tracking-widest text-slate-500 mb-2"><span>Detection Vector</span><span>{(msg.metadata.ml.confidence * 100).toFixed(0)}%</span></div>
                                                        <div className="h-1 w-full bg-slate-800 rounded-full overflow-hidden"><div className="h-full transition-all duration-700" style={{ width: (msg.metadata.ml.confidence * 100) + '%', backgroundColor: getRiskColor(msg.metadata.ml.risk_level) }} /></div>
                                                    </div>
                                                )}
                                            </div>
                                        </div>
                                    </div>
                                </motion.div>
                            ))}
                            <div ref={chatEndRef} />
                        </>
                    )}
                </div>

                {view === 'chat' && (
                    <div className="p-4 sm:p-6 bg-gradient-to-t from-[#020617] to-transparent sticky bottom-0">
                        <form onSubmit={handleAnalyze} className="glass-panel p-2 flex items-center gap-3 border-white/10 bg-slate-900/60 rounded-[2rem] shadow-2xl">
                            <input value={inputText} onChange={(e) => setInputText(e.target.value)} placeholder="Analyze item..." className="flex-1 bg-transparent border-none focus:ring-0 text-sm sm:text-base py-3 sm:py-5 px-4 text-slate-100 placeholder:text-slate-700" />
                            <button disabled={!inputText.trim() || isScanning} className="bg-blue-600 p-4 sm:p-5 rounded-[1.5rem] transition-all shadow-xl active:scale-95"><Icon name={isScanning ? "Loader2" : "Zap"} className={`w-5 h-5 sm:w-7 sm:h-7 text-white ${isScanning ? 'animate-spin' : ''}`} /></button>
                        </form>
                    </div>
                )}
            </main>

            {/* 📊 Intelligence (Desktop Right, Tablet Right Sidebar) */}
            <aside className="hidden lg:flex w-80 m-6 ml-0 flex-col gap-6 overflow-y-auto scrollbar-hide">
                <IntelligencePanel metadata={activeMetadata} confidence={0.9} />
            </aside>

            {/* ⚡ Bottom Nav (Mobile/Tablet only) */}
            <div className="fixed bottom-0 left-0 right-0 h-20 bg-slate-950/80 backdrop-blur-3xl border-t border-white/5 lg:hidden z-50 flex items-center justify-around px-4">
                {[ 
                    {id: 'chat', icon: 'MessageSquare'}, 
                    {id: 'analysis', icon: 'Activity'}, 
                    {id: 'dashboard', icon: 'PieChart'} 
                ].map(v => (
                    <button key={v.id} onClick={() => setView(v.id)} className={`flex flex-col items-center gap-1.5 p-3 rounded-2xl transition-all ${view === v.id ? 'bg-blue-600/10 text-blue-500' : 'text-slate-600'}`}>
                        <Icon name={v.icon} className="w-6 h-6" />
                        <span className="text-[8px] font-black uppercase tracking-widest">{v.id}</span>
                    </button>
                ))}
            </div>
        </div>
    )
}

export default App
