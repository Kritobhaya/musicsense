import React, { useState, useEffect } from 'react';
import axios from 'axios';
import { 
  ShieldCheck, 
  Search, 
  Music, 
  Trash2, 
  Activity, 
  Volume2, 
  ArrowRightLeft,
  ChevronRight,
  Database,
  Sparkles,
  Zap,
  Plus
} from 'lucide-react';
import { motion, AnimatePresence } from 'framer-motion';

const API_BASE = "http://localhost:8000";

function App() {
  const [activeTab, setActiveTab] = useState('duplicates');
  const [duplicateGroups, setDuplicateGroups] = useState([]);
  const [discoveryHistory, setDiscoveryHistory] = useState([]);
  const [recommendations, setRecommendations] = useState([]);
  const [isScanning, setIsScanning] = useState(false);
  const [scanPath, setScanPath] = useState("C:\\Users\\amritan.sri\\Downloads\\exploring_new_gwn");
  const [isCapturing, setIsCapturing] = useState(false);
  const [isLoadingRecs, setIsLoadingRecs] = useState(false);

  // Fetch initial data
  useEffect(() => {
    fetchDuplicates();
    fetchRecommendations();
  }, []);

  const fetchDuplicates = async () => {
    try {
      const res = await axios.get(`${API_BASE}/duplicates`);
      setDuplicateGroups(res.data);
    } catch (err) {
      console.error("Failed to fetch duplicates", err);
    }
  };

  const fetchRecommendations = async () => {
    setIsLoadingRecs(true);
    try {
      const res = await axios.get(`${API_BASE}/recommendations?limit=6`);
      setRecommendations(res.data);
    } catch (err) {
      console.error("Failed to fetch recommendations", err);
    } finally {
      setIsLoadingRecs(false);
    }
  };

  const handleScan = async () => {
    setIsScanning(true);
    try {
      await axios.post(`${API_BASE}/scan?path=${encodeURIComponent(scanPath)}`);
      // Start polling for results
      setTimeout(() => {
        fetchDuplicates();
        fetchRecommendations(); // Refresh recs too as library changed
      }, 5000);
    } catch (err) {
      alert("Scan failed");
    } finally {
      setIsScanning(false);
    }
  };

  const handleLiveIdentify = async () => {
    setIsCapturing(true);
    try {
      const res = await axios.get(`${API_BASE}/identify-live?duration=10`);
      if (res.data.match) {
        setDiscoveryHistory(prev => [res.data.match, ...prev]);
      } else {
        alert("No match found in clear air.");
      }
    } catch (err) {
      console.error(err);
    } finally {
      setIsCapturing(false);
    }
  };

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <div className="w-72 glass m-4 mr-2 p-6 flex flex-col gap-8 shadow-2xl">
        <div className="flex items-center gap-3">
          <div className="p-2 bg-indigo-500 rounded-xl shadow-lg shadow-indigo-500/40">
            <ShieldCheck size={28} color="white" />
          </div>
          <h1 className="text-2xl font-extrabold tracking-tight">SonicVault</h1>
        </div>

        <nav className="flex flex-col gap-2">
          <NavButton 
            active={activeTab === 'duplicates'} 
            onClick={() => setActiveTab('duplicates')}
            icon={<ArrowRightLeft size={20} />}
            label="The Duel"
            sub="Clean Library"
          />
          <NavButton 
            active={activeTab === 'discovery'} 
            onClick={() => setActiveTab('discovery')}
            icon={<Activity size={20} />}
            label="Live Feed"
            sub="Identifying Mode"
          />
          <NavButton 
            active={activeTab === 'pulse'} 
            onClick={() => setActiveTab('pulse')}
            icon={<Sparkles size={20} />}
            label="Sonic Pulse"
            sub="Discovery Engine"
          />
        </nav>

        <div className="mt-auto pt-6 border-t border-white/5">
          <div className="text-xs text-slate-500 font-semibold uppercase mb-4 px-2">Library Stats</div>
          <div className="space-y-3">
            <StatRow label="Groups Found" value={duplicateGroups.length} />
            <StatRow label="Files Analyzed" value={duplicateGroups.reduce((acc, g) => acc + g.files.length, 0)} />
          </div>
        </div>
      </div>

      {/* Main Content */}
      <main className="flex-1 m-4 ml-2 flex flex-col overflow-hidden">
        <header className="glass p-6 mb-4 flex justify-between items-center bg-white/5 border-white/10">
          <div>
            <h2 className="text-xl font-bold">
              {activeTab === 'duplicates' && 'Duplicate Duel'}
              {activeTab === 'discovery' && 'Discovery History'}
              {activeTab === 'pulse' && 'Sonic Pulse Discovery'}
            </h2>
            <p className="text-sm text-slate-400">
              {activeTab === 'duplicates' && 'Keep the best, delete the rest.'}
              {activeTab === 'discovery' && 'Songs identified on your system.'}
              {activeTab === 'pulse' && 'AI-powered recommendations based on your library vibe.'}
            </p>
          </div>
          
          {activeTab === 'duplicates' && (
            <div className="flex gap-3 items-center">
              <div className="relative">
                 <input 
                  type="text" 
                  value={scanPath}
                  onChange={(e) => setScanPath(e.target.value)}
                  className="bg-slate-800/50 border border-white/10 rounded-lg px-4 py-2 text-sm w-80 focus:outline-none focus:ring-2 focus:ring-indigo-500/50"
                  placeholder="Library Path"
                />
              </div>
              <button 
                onClick={handleScan}
                disabled={isScanning}
                className="glow-button flex items-center gap-2 py-2"
              >
                {isScanning ? <Search size={18} className="animate-spin" /> : <Search size={18} />}
                {isScanning ? "Scanning..." : "Scan Folder"}
              </button>
            </div>
          )}

          {activeTab === 'discovery' && (
             <button 
                onClick={handleLiveIdentify}
                disabled={isCapturing}
                className={`glow-button flex items-center gap-2 py-2 ${isCapturing ? 'animate-pulse' : ''}`}
                style={{ background: isCapturing ? '#0891b2' : '' }}
              >
                <Volume2 size={18} />
                {isCapturing ? "Listening..." : "Capture Sample"}
              </button>
          )}

          {activeTab === 'pulse' && (
             <button 
                onClick={fetchRecommendations}
                disabled={isLoadingRecs}
                className="glow-button flex items-center gap-2 py-2"
              >
                <Sparkles size={18} className={isLoadingRecs ? "animate-spin" : ""} />
                {isLoadingRecs ? "Thinking..." : "Refresh Pulse"}
              </button>
          )}
        </header>

        <section className="flex-1 overflow-y-auto pr-2">
          <AnimatePresence mode="wait">
            {activeTab === 'duplicates' && (
              <motion.div 
                key="dupes"
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -20 }}
                className="flex flex-col gap-6"
              >
                {duplicateGroups.length === 0 ? (
                  <EmptyState icon={<Database size={48} />} title="No Duplicates Found" sub="Scan your music folder to find perceptual duplicates." />
                ) : (
                  duplicateGroups.map((group, idx) => (
                    <DuelCard key={idx} group={group} />
                  ))
                )}
              </motion.div>
            )}

            {activeTab === 'discovery' && (
              <motion.div 
                key="discovery"
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -20 }}
                className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4"
              >
                 {discoveryHistory.length === 0 ? (
                  <div className="col-span-full">
                    <EmptyState icon={<Music size={48} />} title="Silence is Golden" sub="Identified tracks from your system audio will appear here." />
                  </div>
                ) : (
                  discoveryHistory.map((track, idx) => (
                    <DiscoveryCard key={idx} track={track} />
                  ))
                )}
              </motion.div>
            )}

            {activeTab === 'pulse' && (
              <motion.div 
                key="pulse"
                initial={{ opacity: 0, x: 20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: -20 }}
                className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6"
              >
                 {recommendations.length === 0 ? (
                  <div className="col-span-full">
                    <EmptyState icon={<Zap size={48} />} title="Pulse Offline" sub="We need some tracks in your library to start the pulse discovery." />
                  </div>
                ) : (
                  recommendations.map((rec, idx) => (
                    <PulseCard key={idx} track={rec} />
                  ))
                )}
              </motion.div>
            )}
          </AnimatePresence>
        </section>
      </main>
    </div>
  );
}

function NavButton({ active, onClick, icon, label, sub }) {
  return (
    <button 
      onClick={onClick}
      className={`group flex items-center gap-4 p-3 rounded-xl transition-all duration-300 ${active ? 'bg-indigo-500/20 border border-indigo-500/30' : 'hover:bg-white/5'}`}
    >
      <div className={`p-2 rounded-lg transition-colors ${active ? 'bg-indigo-500 text-white' : 'bg-slate-800 text-slate-400 group-hover:text-slate-200'}`}>
        {icon}
      </div>
      <div className="text-left">
        <div className={`font-semibold ${active ? 'text-white' : 'text-slate-400 group-hover:text-slate-200'}`}>{label}</div>
        <div className="text-[10px] text-slate-500 font-bold uppercase tracking-widest">{sub}</div>
      </div>
      {active && <ChevronRight size={16} className="ml-auto text-indigo-400" />}
    </button>
  );
}

function StatRow({ label, value }) {
  return (
    <div className="flex justify-between items-center text-sm">
      <span className="text-slate-500">{label}</span>
      <span className="text-slate-200 font-mono font-bold">{value}</span>
    </div>
  );
}

function DuelCard({ group }) {
  const sortedFiles = [...group.files].sort((a, b) => b.bitrate - a.bitrate);
  
  return (
    <div className="glass p-6 bg-white/5">
      <div className="flex items-center gap-2 mb-6">
        <span className="bg-indigo-500/20 text-indigo-400 text-[10px] font-bold px-2 py-0.5 rounded border border-indigo-500/30">MATCH DETECTED</span>
        <div className="h-px flex-1 bg-white/5"></div>
        <span className="text-xs text-slate-500 font-mono italic">{group.fingerprint.substring(0, 12)}...</span>
      </div>

      <div className="grid grid-cols-2 gap-8">
        {group.files.map((file, idx) => {
          const isWinner = file.path === sortedFiles[0].path;
          return (
            <div key={idx} className={`relative p-5 rounded-2xl border ${isWinner ? 'border-indigo-500/50 bg-indigo-500/5' : 'border-white/5 bg-slate-900/50'}`}>
              {isWinner && (
                <div className="absolute -top-3 left-1/2 -translate-x-1/2 bg-indigo-500 text-white text-[8px] font-black px-2 py-1 rounded shadow-xl uppercase tracking-widest">
                  Superior Quality
                </div>
              )}
              
              <div className="flex gap-4">
                <div className="w-12 h-12 bg-slate-700/50 rounded flex items-center justify-center text-slate-500 shrink-0">
                  <Music size={24} />
                </div>
                <div className="min-w-0">
                  <div className="text-sm font-bold truncate text-slate-200" title={file.path}>
                    {file.path.split('\\').pop()}
                  </div>
                  <div className="text-[10px] text-slate-500 truncate mb-4">{file.path}</div>
                  
                  <div className="flex gap-4 mt-2">
                    <QualityStat label="Format" value={file.format.toUpperCase()} />
                    <QualityStat label="Bitrate" value={file.bitrate + " kbps"} />
                    <QualityStat label="Sample" value={(file.sample_rate / 1000).toFixed(1) + " kHz"} />
                  </div>
                </div>
              </div>

              <div className="mt-6 flex gap-2">
                <button className="flex-1 flex justify-center items-center gap-2 py-2 rounded-lg bg-slate-800 hover:bg-slate-700 text-xs font-bold text-slate-300 transition-colors">
                   Preview
                </button>
                <button className={`flex-1 flex justify-center items-center gap-2 py-2 rounded-lg text-xs font-bold transition-all ${isWinner ? 'bg-indigo-600 hover:bg-indigo-500 text-white' : 'bg-red-500/10 hover:bg-red-500/20 text-red-400 border border-red-500/20'}`}>
                  {isWinner ? <ShieldCheck size={14} /> : <Trash2 size={14} />}
                  {isWinner ? 'Keep this' : 'Delete'}
                </button>
              </div>
            </div>
          )
        })}
      </div>
    </div>
  );
}

function QualityStat({ label, value }) {
  return (
    <div>
      <div className="text-[9px] text-slate-500 uppercase font-black tracking-tighter">{label}</div>
      <div className="text-xs font-bold text-slate-300">{value}</div>
    </div>
  );
}

function DiscoveryCard({ track }) {
  return (
    <motion.div 
      initial={{ scale: 0.9, opacity: 0 }}
      animate={{ scale: 1, opacity: 1 }}
      className="glass p-4 bg-white/5 hover:bg-white/10 transition-colors group"
    >
      <div className="relative aspect-square bg-slate-800 rounded-lg mb-4 flex items-center justify-center overflow-hidden">
        <Music size={48} className="text-slate-600 group-hover:scale-110 transition-transform duration-500" />
        <div className="absolute bottom-2 right-2 bg-indigo-500/80 backdrop-blur text-[8px] font-black px-1.5 py-0.5 rounded text-white shadow-lg">
          {(track.score * 100).toFixed(0)}% MATCH
        </div>
      </div>
      <h3 className="font-bold text-sm truncate">{track.title}</h3>
      <p className="text-xs text-slate-400 truncate">{track.artist}</p>
      <div className="mt-4 flex gap-2">
        <button className="flex-1 py-1.5 rounded bg-indigo-500/20 text-indigo-400 text-[10px] font-bold hover:bg-indigo-500/30 transition-colors">SAVE TO LOG</button>
        <button className="p-1.5 rounded bg-white/5 text-slate-400 hover:text-white transition-colors">
          <Trash2 size={14} />
        </button>
      </div>
    </motion.div>
  );
}

function PulseCard({ track }) {
  return (
    <motion.div 
      whileHover={{ y: -5 }}
      className="glass p-5 bg-white/5 border-white/10 group relative overflow-hidden"
    >
      <div className="absolute -right-8 -top-8 w-24 h-24 bg-indigo-500/10 rounded-full blur-2xl group-hover:bg-indigo-500/20 transition-all"></div>
      
      <div className="flex justify-between items-start mb-4">
        <div className="w-14 h-14 bg-indigo-500/20 rounded-2xl flex items-center justify-center text-indigo-400 shadow-inner">
           <Zap size={28} />
        </div>
        <div className="text-right">
          <div className="text-[10px] font-black text-indigo-400 uppercase tracking-widest">{track.match_score}% VIBE</div>
          <div className="text-[9px] text-slate-500 font-bold uppercase">{track.genre}</div>
        </div>
      </div>

      <div className="mb-6">
        <h3 className="font-bold text-lg text-slate-100 group-hover:text-indigo-300 transition-colors">{track.title}</h3>
        <p className="text-sm text-slate-400 font-medium">{track.artist}</p>
      </div>

      <div className="flex items-center gap-2 mb-6">
        <span className="text-[9px] bg-white/5 border border-white/10 px-2 py-0.5 rounded text-slate-500 font-bold">
           {track.vibe}
        </span>
        <span className="text-[9px] text-slate-500 font-bold italic">
          "{track.reason}"
        </span>
      </div>

      <div className="flex gap-2">
        <button className="flex-1 py-2 bg-indigo-600 hover:bg-indigo-500 rounded-lg text-xs font-bold text-white transition-all shadow-lg shadow-indigo-600/20">
          Listen Now
        </button>
        <button className="p-2 bg-white/5 hover:bg-white/10 rounded-lg text-slate-400 hover:text-white transition-colors border border-white/5">
          <Plus size={16} />
        </button>
      </div>
    </motion.div>
  );
}

function EmptyState({ icon, title, sub }) {
  return (
    <div className="flex flex-col items-center justify-center py-20 text-center glass border-dashed">
      <div className="text-slate-700 mb-4">{icon}</div>
      <h3 className="text-lg font-bold text-slate-400">{title}</h3>
      <p className="text-sm text-slate-500 max-w-xs">{sub}</p>
    </div>
  );
}

export default App;
