"use client";

import React, { useState, useEffect, useRef, useCallback } from "react";
import {
  Activity,
  MessageSquare,
  Pill,
  CalendarDays,
  Heart,
  ShieldCheck,
  Send,
  LogOut,
  ChevronRight,
  TrendingUp,
  Droplets,
  Footprints,
  Moon,
  Bot,
  User,
  AlertTriangle,
  BookOpen,
  X,
  Menu,
  Sparkles,
  Clock,
} from "lucide-react";
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
} from "recharts";
import { api, getAuthToken, setAuthToken, removeAuthToken } from "@/utils/api";

/* ================================================================
   TYPES
   ================================================================ */
interface UserData {
  id: number;
  email: string;
  full_name?: string;
  role: string;
}

interface AgentStep {
  agent: string;
  action: string;
  message: string;
  timestamp: string;
}

interface ChatMessage {
  id: string;
  role: "user" | "assistant";
  content: string;
  steps?: AgentStep[];
  timestamp: Date;
}

interface Analytics {
  medication_adherence: number;
  appointments: {
    scheduled: number;
    completed: number;
    cancelled: number;
    total: number;
  };
  wellness_trends: { date: string; sleep: number; water: number; steps: number }[];
  symptom_trends: { date: string; severity: number }[];
}

interface Medication {
  id: number;
  name: string;
  dosage: string;
  frequency: string;
  times: string;
  active: boolean;
  start_date: string;
  end_date?: string;
}

/* ================================================================
   AUTH SCREEN
   ================================================================ */
function AuthScreen({ onAuth }: { onAuth: (u: UserData) => void }) {
  const [mode, setMode] = useState<"login" | "register">("login");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [fullName, setFullName] = useState("");
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError("");
    setLoading(true);
    try {
      if (mode === "register") {
        await api.register({ email, password, full_name: fullName || undefined });
      }
      const tokenRes = await api.login({ email, password });
      setAuthToken(tokenRes.access_token);
      const user = await api.me();
      onAuth(user);
    } catch (err: any) {
      setError(err.message || "Something went wrong");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="auth-container">
      {/* Background decorative blobs */}
      <div
        style={{
          position: "fixed",
          top: "-20%",
          right: "-10%",
          width: "500px",
          height: "500px",
          borderRadius: "50%",
          background: "radial-gradient(circle, rgba(14,165,233,0.12) 0%, transparent 70%)",
          pointerEvents: "none",
        }}
      />
      <div
        style={{
          position: "fixed",
          bottom: "-15%",
          left: "-8%",
          width: "400px",
          height: "400px",
          borderRadius: "50%",
          background: "radial-gradient(circle, rgba(139,92,246,0.1) 0%, transparent 70%)",
          pointerEvents: "none",
        }}
      />

      <div className="auth-card animate-fade-in-up">
        <div className="glass-card-static p-8" style={{ borderRadius: "1.5rem" }}>
          {/* Logo */}
          <div className="flex items-center gap-3 mb-6">
            <div
              className="stat-icon-blue flex items-center justify-center"
              style={{ width: 48, height: 48, borderRadius: 14 }}
            >
              <Heart size={24} color="white" />
            </div>
            <div>
              <h1 className="text-2xl font-bold text-foreground">DoctorAI</h1>
              <p className="text-xs text-muted" style={{ marginTop: -2 }}>
                Rural Health Assistant
              </p>
            </div>
          </div>

          <p className="text-sm text-muted mb-6">
            {mode === "login"
              ? "Sign in to access your health dashboard"
              : "Create a new account to get started"}
          </p>

          <form onSubmit={handleSubmit} className="flex flex-col gap-4">
            {mode === "register" && (
              <input
                id="auth-fullname"
                className="glass-input"
                type="text"
                placeholder="Full Name"
                value={fullName}
                onChange={(e) => setFullName(e.target.value)}
              />
            )}
            <input
              id="auth-email"
              className="glass-input"
              type="email"
              placeholder="Email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
            <input
              id="auth-password"
              className="glass-input"
              type="password"
              placeholder="Password"
              required
              minLength={6}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />

            {error && (
              <div
                className="flex items-center gap-2 text-sm animate-fade-in"
                style={{ color: "var(--emergency)" }}
              >
                <AlertTriangle size={14} />
                {error}
              </div>
            )}

            <button
              id="auth-submit"
              type="submit"
              className="btn-primary flex items-center justify-center gap-2"
              disabled={loading}
              style={{ height: 44 }}
            >
              {loading ? (
                <div
                  className="animate-spin"
                  style={{
                    width: 18,
                    height: 18,
                    border: "2px solid rgba(255,255,255,0.3)",
                    borderTopColor: "white",
                    borderRadius: "50%",
                  }}
                />
              ) : (
                <>
                  <ShieldCheck size={16} />
                  {mode === "login" ? "Sign In" : "Create Account"}
                </>
              )}
            </button>
          </form>

          <div className="text-center mt-5">
            <button
              className="text-sm text-muted hover:text-primary transition-colors cursor-pointer"
              onClick={() => {
                setMode(mode === "login" ? "register" : "login");
                setError("");
              }}
              style={{ background: "none", border: "none" }}
            >
              {mode === "login"
                ? "Don't have an account? Register"
                : "Already have an account? Sign In"}
            </button>
          </div>

          {/* Security badge */}
          <div
            className="flex items-center justify-center gap-1.5 mt-6 text-muted"
            style={{ fontSize: "0.6875rem" }}
          >
            <ShieldCheck size={12} />
            <span>End-to-end encrypted · Prompt Injection Shield active</span>
          </div>
        </div>
      </div>
    </div>
  );
}

/* ================================================================
   STAT CARD
   ================================================================ */
function StatCard({
  icon: Icon,
  label,
  value,
  subtext,
  gradient,
  delay = 0,
}: {
  icon: any;
  label: string;
  value: string | number;
  subtext?: string;
  gradient: string;
  delay?: number;
}) {
  return (
    <div
      className="glass-card p-5 flex items-start gap-4"
      style={{ animationDelay: `${delay}ms`, animationFillMode: "both" }}
    >
      <div
        className={`${gradient} flex items-center justify-center flex-shrink-0`}
        style={{ width: 44, height: 44, borderRadius: 12 }}
      >
        <Icon size={20} color="white" />
      </div>
      <div className="flex-1 min-w-0">
        <p className="text-xs text-muted font-medium uppercase tracking-wider mb-0.5">
          {label}
        </p>
        <p className="text-2xl font-bold text-foreground leading-tight">{value}</p>
        {subtext && (
          <p className="text-xs text-muted mt-0.5">{subtext}</p>
        )}
      </div>
    </div>
  );
}

/* ================================================================
   CHAT PANEL
   ================================================================ */
function ChatPanel({ isMobileOpen, onMobileClose }: { isMobileOpen: boolean; onMobileClose: () => void }) {
  const [messages, setMessages] = useState<ChatMessage[]>([
    {
      id: "welcome",
      role: "assistant",
      content:
        "👋 **Hello! I'm DoctorAI**, your rural health assistant.\n\nI can help you with:\n- 🩺 **Symptom triage** – describe what you're feeling\n- 💊 **Medication reminders** – ask about your schedule\n- 📅 **Appointments** – plan doctor visits\n- 📚 **Health education** – learn about conditions\n- 🧘 **Wellness coaching** – tips for better health\n\nHow can I help you today?",
      timestamp: new Date(),
    },
  ]);
  const [input, setInput] = useState("");
  const [isTyping, setIsTyping] = useState(false);
  const [expandedSteps, setExpandedSteps] = useState<string | null>(null);
  const scrollRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, isTyping]);

  const sendMessage = useCallback(async () => {
    const text = input.trim();
    if (!text || isTyping) return;
    setInput("");

    const userMsg: ChatMessage = {
      id: `user-${Date.now()}`,
      role: "user",
      content: text,
      timestamp: new Date(),
    };
    setMessages((prev) => [...prev, userMsg]);
    setIsTyping(true);

    try {
      const res = await api.chat(text);
      const aiMsg: ChatMessage = {
        id: `ai-${Date.now()}`,
        role: "assistant",
        content: res.response,
        steps: res.steps,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, aiMsg]);
    } catch (err: any) {
      const errMsg: ChatMessage = {
        id: `err-${Date.now()}`,
        role: "assistant",
        content: `⚠️ **Error**: ${err.message || "Could not reach the server. Please try again."}`,
        timestamp: new Date(),
      };
      setMessages((prev) => [...prev, errMsg]);
    } finally {
      setIsTyping(false);
      setTimeout(() => inputRef.current?.focus(), 100);
    }
  }, [input, isTyping]);

  const formatContent = (text: string) => {
    // Very simple markdown-like rendering
    return text.split("\n").map((line, i) => {
      let processed = line
        .replace(/\*\*(.+?)\*\*/g, "<strong>$1</strong>")
        .replace(/\*(.+?)\*/g, "<em>$1</em>");
      if (line.startsWith("- ")) {
        processed = `<span style="margin-left:0.5rem">• ${processed.slice(2)}</span>`;
      }
      return (
        <span key={i}>
          <span dangerouslySetInnerHTML={{ __html: processed }} />
          {i < text.split("\n").length - 1 && <br />}
        </span>
      );
    });
  };

  return (
    <div
      className={`
        flex flex-col h-full
        fixed top-0 right-0 bottom-0 z-50
        md:relative md:z-auto
        transition-transform duration-300
        ${isMobileOpen ? "translate-x-0" : "translate-x-full md:translate-x-0"}
      `}
      style={{
        width: "var(--sidebar-width)",
        maxWidth: "100vw",
        background: "rgba(255,255,255,0.55)",
        backdropFilter: "blur(20px) saturate(180%)",
        borderLeft: "1px solid rgba(14, 165, 233, 0.08)",
      }}
    >
      {/* Header */}
      <div
        className="flex items-center justify-between px-5 py-4"
        style={{ borderBottom: "1px solid var(--border)" }}
      >
        <div className="flex items-center gap-2.5">
          <div
            className="stat-icon-blue flex items-center justify-center"
            style={{ width: 34, height: 34, borderRadius: 10 }}
          >
            <Bot size={18} color="white" />
          </div>
          <div>
            <h2 className="text-sm font-semibold text-foreground">DoctorAI Chat</h2>
            <p className="text-xs text-muted flex items-center gap-1">
              <span
                style={{
                  width: 6,
                  height: 6,
                  borderRadius: "50%",
                  background: "var(--emerald)",
                  display: "inline-block",
                }}
              />
              Multi-Agent System Active
            </p>
          </div>
        </div>
        <button
          className="md:hidden p-1.5 rounded-lg hover:bg-black/5 transition-colors"
          onClick={onMobileClose}
          style={{ background: "none", border: "none", cursor: "pointer" }}
          aria-label="Close chat"
        >
          <X size={18} className="text-muted" />
        </button>
      </div>

      {/* Messages */}
      <div ref={scrollRef} className="flex-1 overflow-y-auto px-4 py-4 flex flex-col gap-4">
        {messages.map((msg) => (
          <div
            key={msg.id}
            className={`flex flex-col gap-1 animate-fade-in ${msg.role === "user" ? "items-end" : "items-start"}`}
          >
            <div
              className={`max-w-[88%] px-4 py-3 text-sm leading-relaxed ${
                msg.role === "user" ? "chat-bubble-user" : "chat-bubble-ai"
              }`}
            >
              {formatContent(msg.content)}
            </div>

            {/* Agent Steps accordion */}
            {msg.steps && msg.steps.length > 0 && (
              <div className="max-w-[88%] w-full">
                <button
                  className="flex items-center gap-1.5 text-xs text-muted hover:text-primary transition-colors mt-1 cursor-pointer"
                  onClick={() =>
                    setExpandedSteps(expandedSteps === msg.id ? null : msg.id)
                  }
                  style={{ background: "none", border: "none" }}
                >
                  <Sparkles size={12} />
                  {expandedSteps === msg.id ? "Hide" : "View"} Agent Steps ({msg.steps.length})
                  <ChevronRight
                    size={12}
                    style={{
                      transform: expandedSteps === msg.id ? "rotate(90deg)" : "none",
                      transition: "transform 0.2s",
                    }}
                  />
                </button>
                {expandedSteps === msg.id && (
                  <div
                    className="mt-2 px-3 py-3 animate-fade-in"
                    style={{
                      background: "rgba(14, 165, 233, 0.03)",
                      borderRadius: "var(--radius-lg)",
                      border: "1px solid rgba(14, 165, 233, 0.08)",
                    }}
                  >
                    {msg.steps.map((step, i) => (
                      <div key={i} className="agent-step-line mb-3 last:mb-0">
                        <div className="agent-step-dot" />
                        <div>
                          <div className="flex items-center gap-2 flex-wrap">
                            <span className="badge badge-blue">{step.agent}</span>
                            <span
                              className="text-xs font-medium"
                              style={{ color: "var(--violet)" }}
                            >
                              {step.action}
                            </span>
                          </div>
                          <p className="text-xs text-muted mt-1 leading-relaxed">
                            {step.message}
                          </p>
                        </div>
                      </div>
                    ))}
                  </div>
                )}
              </div>
            )}

            <span className="text-xs text-muted-light px-1" style={{ fontSize: "0.625rem" }}>
              {msg.timestamp.toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
            </span>
          </div>
        ))}

        {/* Typing indicator */}
        {isTyping && (
          <div className="flex items-start gap-2 animate-fade-in">
            <div className="chat-bubble-ai px-4 py-3 flex items-center gap-1.5">
              <div className="typing-dot" />
              <div className="typing-dot" />
              <div className="typing-dot" />
            </div>
          </div>
        )}
      </div>

      {/* Input */}
      <div className="px-4 py-3" style={{ borderTop: "1px solid var(--border)" }}>
        <div className="flex items-center gap-2">
          <input
            ref={inputRef}
            id="chat-input"
            className="glass-input flex-1"
            type="text"
            placeholder="Describe your symptoms or ask a question..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={(e) => e.key === "Enter" && sendMessage()}
            disabled={isTyping}
          />
          <button
            id="chat-send"
            className="btn-primary flex items-center justify-center"
            style={{ width: 42, height: 42, padding: 0 }}
            onClick={sendMessage}
            disabled={isTyping || !input.trim()}
            aria-label="Send message"
          >
            <Send size={16} />
          </button>
        </div>
      </div>

      {/* Disclaimer */}
      <div className="disclaimer-bar">
        ⚠️ DoctorAI is NOT a substitute for professional medical advice, diagnosis, or treatment.
      </div>
    </div>
  );
}

/* ================================================================
   MEDICATION SCHEDULE WIDGET
   ================================================================ */
function MedicationWidget({ medications }: { medications: Medication[] }) {
  const getNextDose = (times: string): string => {
    const now = new Date();
    const currentMinutes = now.getHours() * 60 + now.getMinutes();
    const slots = times.split(",").map((t) => t.trim());
    for (const slot of slots) {
      const [h, m] = slot.split(":").map(Number);
      if (h * 60 + m > currentMinutes) return slot;
    }
    return slots[0] + " (tomorrow)";
  };

  if (medications.length === 0) {
    return (
      <div className="glass-card p-5">
        <div className="flex items-center gap-2 mb-3">
          <Pill size={18} className="text-primary" />
          <h3 className="text-sm font-semibold text-foreground">Medication Schedule</h3>
        </div>
        <p className="text-sm text-muted">
          No medications tracked yet. Chat with DoctorAI to add your first medication!
        </p>
      </div>
    );
  }

  return (
    <div className="glass-card p-5">
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-2">
          <Pill size={18} className="text-primary" />
          <h3 className="text-sm font-semibold text-foreground">Medication Schedule</h3>
        </div>
        <span className="badge badge-blue">{medications.filter((m) => m.active).length} active</span>
      </div>
      <div className="flex flex-col gap-2.5">
        {medications.slice(0, 4).map((med) => (
          <div
            key={med.id}
            className="flex items-center justify-between p-3 rounded-xl"
            style={{
              background: "rgba(14, 165, 233, 0.04)",
              border: "1px solid rgba(14, 165, 233, 0.06)",
            }}
          >
            <div>
              <p className="text-sm font-medium text-foreground">{med.name}</p>
              <p className="text-xs text-muted">
                {med.dosage} · {med.frequency}
              </p>
            </div>
            <div className="text-right">
              <div className="flex items-center gap-1 text-xs text-primary font-medium">
                <Clock size={12} />
                {getNextDose(med.times)}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
}

/* ================================================================
   CUSTOM CHART TOOLTIP
   ================================================================ */
function CustomTooltip({ active, payload, label }: any) {
  if (!active || !payload?.length) return null;
  return (
    <div
      className="glass-card-static px-3 py-2"
      style={{ borderRadius: 10, fontSize: "0.75rem" }}
    >
      <p className="font-medium text-foreground mb-0.5">{label}</p>
      {payload.map((p: any, i: number) => (
        <p key={i} style={{ color: p.color }} className="flex items-center gap-1">
          <span
            style={{ width: 6, height: 6, borderRadius: "50%", background: p.color, display: "inline-block" }}
          />
          {p.name}: <strong>{typeof p.value === "number" ? p.value.toFixed(1) : p.value}</strong>
        </p>
      ))}
    </div>
  );
}

/* ================================================================
   MAIN DASHBOARD
   ================================================================ */
function DashboardView({
  user,
  onLogout,
}: {
  user: UserData;
  onLogout: () => void;
}) {
  const [analytics, setAnalytics] = useState<Analytics | null>(null);
  const [medications, setMedications] = useState<Medication[]>([]);
  const [loading, setLoading] = useState(true);
  const [chatOpen, setChatOpen] = useState(false);

  useEffect(() => {
    const load = async () => {
      try {
        const [analyticsData, medsData] = await Promise.all([
          api.getAnalytics(),
          api.getMedications(true),
        ]);
        setAnalytics(analyticsData);
        setMedications(medsData);
      } catch (err) {
        // If auth fails, still show UI with empty data
        console.error("Failed to load data:", err);
      } finally {
        setLoading(false);
      }
    };
    load();
  }, []);

  const wellnessChartData =
    analytics?.wellness_trends.map((w) => ({
      date: w.date.slice(5), // MM-DD
      Sleep: w.sleep,
      "Water (L)": +(w.water / 1000).toFixed(1),
      "Steps (K)": +(w.steps / 1000).toFixed(1),
    })) || [];

  const symptomChartData =
    analytics?.symptom_trends.map((s) => ({
      date: s.date.slice(5),
      Severity: +(s.severity * 10).toFixed(1),
    })) || [];

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Main content area */}
      <div className="flex-1 flex flex-col min-w-0 overflow-hidden">
        {/* Header */}
        <header
          className="flex items-center justify-between px-6 py-4 glass-panel"
          style={{ borderBottom: "1px solid var(--border)", zIndex: 30 }}
        >
          <div className="flex items-center gap-3">
            <div
              className="stat-icon-blue flex items-center justify-center"
              style={{ width: 38, height: 38, borderRadius: 11 }}
            >
              <Heart size={20} color="white" />
            </div>
            <div>
              <h1 className="text-lg font-bold text-foreground leading-tight">DoctorAI</h1>
              <p className="text-xs text-muted">
                Welcome, {user.full_name || user.email.split("@")[0]}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            {/* Mobile chat toggle */}
            <button
              id="toggle-chat-mobile"
              className="md:hidden btn-ghost flex items-center gap-1.5"
              onClick={() => setChatOpen(true)}
            >
              <MessageSquare size={15} />
              Chat
            </button>
            <button
              id="logout-btn"
              className="btn-ghost flex items-center gap-1.5"
              onClick={onLogout}
            >
              <LogOut size={14} />
              <span className="hidden sm:inline">Sign Out</span>
            </button>
          </div>
        </header>

        {/* Scrollable Content */}
        <main className="flex-1 overflow-y-auto p-5 md:p-7">
          <div className="max-w-6xl mx-auto">
            {/* Section: Stats */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mb-7">
              <StatCard
                icon={Activity}
                label="Medication Adherence"
                value={loading ? "—" : `${analytics?.medication_adherence ?? 0}%`}
                subtext="Based on logged doses"
                gradient="stat-icon-blue"
                delay={0}
              />
              <StatCard
                icon={CalendarDays}
                label="Appointments"
                value={loading ? "—" : analytics?.appointments.total ?? 0}
                subtext={
                  loading
                    ? ""
                    : `${analytics?.appointments.scheduled ?? 0} scheduled · ${analytics?.appointments.completed ?? 0} done`
                }
                gradient="stat-icon-violet"
                delay={80}
              />
              <StatCard
                icon={Moon}
                label="Avg Sleep"
                value={
                  loading
                    ? "—"
                    : `${(
                        (analytics?.wellness_trends.reduce((s, w) => s + w.sleep, 0) ?? 0) /
                        Math.max(analytics?.wellness_trends.length ?? 1, 1)
                      ).toFixed(1)}h`
                }
                subtext="Last 7 days"
                gradient="stat-icon-amber"
                delay={160}
              />
              <StatCard
                icon={Footprints}
                label="Avg Steps"
                value={
                  loading
                    ? "—"
                    : `${Math.round(
                        (analytics?.wellness_trends.reduce((s, w) => s + w.steps, 0) ?? 0) /
                          Math.max(analytics?.wellness_trends.length ?? 1, 1)
                      ).toLocaleString()}`
                }
                subtext="Daily average"
                gradient="stat-icon-emerald"
                delay={240}
              />
            </div>

            {/* Section: Charts */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 mb-7">
              {/* Wellness Trends Chart */}
              <div className="glass-card-static p-5">
                <div className="flex items-center gap-2 mb-4">
                  <TrendingUp size={16} className="text-primary" />
                  <h3 className="text-sm font-semibold text-foreground">Wellness Trends</h3>
                  <span className="text-xs text-muted ml-auto">Last 7 entries</span>
                </div>
                {loading ? (
                  <div className="skeleton" style={{ height: 200 }} />
                ) : (
                  <ResponsiveContainer width="100%" height={200}>
                    <AreaChart data={wellnessChartData}>
                      <defs>
                        <linearGradient id="sleepGrad" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="0%" stopColor="#8b5cf6" stopOpacity={0.3} />
                          <stop offset="100%" stopColor="#8b5cf6" stopOpacity={0} />
                        </linearGradient>
                        <linearGradient id="waterGrad" x1="0" y1="0" x2="0" y2="1">
                          <stop offset="0%" stopColor="#0ea5e9" stopOpacity={0.3} />
                          <stop offset="100%" stopColor="#0ea5e9" stopOpacity={0} />
                        </linearGradient>
                      </defs>
                      <CartesianGrid stroke="rgba(148,163,184,0.1)" strokeDasharray="4 4" />
                      <XAxis
                        dataKey="date"
                        tick={{ fontSize: 11, fill: "#94a3b8" }}
                        axisLine={false}
                        tickLine={false}
                      />
                      <YAxis
                        tick={{ fontSize: 11, fill: "#94a3b8" }}
                        axisLine={false}
                        tickLine={false}
                      />
                      <Tooltip content={<CustomTooltip />} />
                      <Area
                        type="monotone"
                        dataKey="Sleep"
                        stroke="#8b5cf6"
                        fill="url(#sleepGrad)"
                        strokeWidth={2}
                        dot={{ r: 3, fill: "#8b5cf6" }}
                      />
                      <Area
                        type="monotone"
                        dataKey="Water (L)"
                        stroke="#0ea5e9"
                        fill="url(#waterGrad)"
                        strokeWidth={2}
                        dot={{ r: 3, fill: "#0ea5e9" }}
                      />
                    </AreaChart>
                  </ResponsiveContainer>
                )}
              </div>

              {/* Symptom Severity Chart */}
              <div className="glass-card-static p-5">
                <div className="flex items-center gap-2 mb-4">
                  <Activity size={16} className="text-rose" />
                  <h3 className="text-sm font-semibold text-foreground">Symptom Severity</h3>
                  <span className="text-xs text-muted ml-auto">Score / 10</span>
                </div>
                {loading ? (
                  <div className="skeleton" style={{ height: 200 }} />
                ) : (
                  <ResponsiveContainer width="100%" height={200}>
                    <LineChart data={symptomChartData}>
                      <CartesianGrid stroke="rgba(148,163,184,0.1)" strokeDasharray="4 4" />
                      <XAxis
                        dataKey="date"
                        tick={{ fontSize: 11, fill: "#94a3b8" }}
                        axisLine={false}
                        tickLine={false}
                      />
                      <YAxis
                        domain={[0, 10]}
                        tick={{ fontSize: 11, fill: "#94a3b8" }}
                        axisLine={false}
                        tickLine={false}
                      />
                      <Tooltip content={<CustomTooltip />} />
                      <Line
                        type="monotone"
                        dataKey="Severity"
                        stroke="#f43f5e"
                        strokeWidth={2.5}
                        dot={{ r: 4, fill: "#f43f5e", stroke: "white", strokeWidth: 2 }}
                        activeDot={{ r: 6, fill: "#f43f5e" }}
                      />
                    </LineChart>
                  </ResponsiveContainer>
                )}
              </div>
            </div>

            {/* Section: Bottom Widgets */}
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-5 mb-7">
              <MedicationWidget medications={medications} />

              {/* Quick Actions */}
              <div className="glass-card p-5">
                <div className="flex items-center gap-2 mb-4">
                  <Sparkles size={18} className="text-violet" />
                  <h3 className="text-sm font-semibold text-foreground">Quick Actions</h3>
                </div>
                <div className="grid grid-cols-2 gap-2.5">
                  {[
                    {
                      icon: Activity,
                      label: "Check Symptoms",
                      color: "stat-icon-rose",
                      prompt: "I have a headache and mild fever",
                    },
                    {
                      icon: Pill,
                      label: "Med Schedule",
                      color: "stat-icon-blue",
                      prompt: "Show me my medication schedule",
                    },
                    {
                      icon: BookOpen,
                      label: "Health Tips",
                      color: "stat-icon-emerald",
                      prompt: "Explain how to prevent dehydration",
                    },
                    {
                      icon: CalendarDays,
                      label: "Appointments",
                      color: "stat-icon-violet",
                      prompt: "Show my upcoming appointments",
                    },
                  ].map((action) => (
                    <button
                      key={action.label}
                      className="flex items-center gap-3 p-3 rounded-xl text-left transition-all hover:scale-[1.02] cursor-pointer"
                      style={{
                        background: "rgba(14, 165, 233, 0.03)",
                        border: "1px solid rgba(14, 165, 233, 0.06)",
                      }}
                      onClick={() => {
                        setChatOpen(true);
                        // Could prefill chat, but keeping it simple
                      }}
                    >
                      <div
                        className={`${action.color} flex items-center justify-center flex-shrink-0`}
                        style={{ width: 32, height: 32, borderRadius: 8 }}
                      >
                        <action.icon size={15} color="white" />
                      </div>
                      <span className="text-sm font-medium text-foreground">{action.label}</span>
                    </button>
                  ))}
                </div>
              </div>
            </div>

            {/* Security & Architecture Info */}
            <div
              className="glass-card-static p-5 mb-4"
              style={{ borderRadius: "var(--radius-xl)" }}
            >
              <div className="flex items-center gap-2 mb-3">
                <ShieldCheck size={16} className="text-emerald" />
                <h3 className="text-sm font-semibold text-foreground">
                  Architecture & Security
                </h3>
              </div>
              <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
                {[
                  {
                    title: "Multi-Agent System",
                    desc: "6 specialized agents coordinated by ADK-style orchestrator",
                    badge: "ADK",
                  },
                  {
                    title: "MCP Integration",
                    desc: "Medical, Medication, Calendar & Journal tool servers",
                    badge: "MCP",
                  },
                  {
                    title: "Security Layer",
                    desc: "JWT auth, input sanitization, prompt injection shield",
                    badge: "Secure",
                  },
                ].map((item) => (
                  <div
                    key={item.title}
                    className="p-3 rounded-lg"
                    style={{
                      background: "rgba(16, 185, 129, 0.04)",
                      border: "1px solid rgba(16, 185, 129, 0.08)",
                    }}
                  >
                    <div className="flex items-center gap-2 mb-1">
                      <span className="badge badge-emerald">{item.badge}</span>
                      <p className="text-xs font-semibold text-foreground">{item.title}</p>
                    </div>
                    <p className="text-xs text-muted leading-relaxed">{item.desc}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </main>
      </div>

      {/* Chat Panel */}
      <ChatPanel isMobileOpen={chatOpen} onMobileClose={() => setChatOpen(false)} />

      {/* Mobile overlay */}
      {chatOpen && (
        <div
          className="fixed inset-0 bg-black/20 z-40 md:hidden"
          onClick={() => setChatOpen(false)}
        />
      )}
    </div>
  );
}

/* ================================================================
   ROOT PAGE
   ================================================================ */
export default function Home() {
  const [user, setUser] = useState<UserData | null>(null);
  const [checking, setChecking] = useState(true);

  useEffect(() => {
    const checkAuth = async () => {
      const token = getAuthToken();
      if (!token) {
        setChecking(false);
        return;
      }
      try {
        const me = await api.me();
        setUser(me);
      } catch {
        removeAuthToken();
      } finally {
        setChecking(false);
      }
    };
    checkAuth();
  }, []);

  const handleLogout = () => {
    removeAuthToken();
    setUser(null);
  };

  if (checking) {
    return (
      <div className="flex items-center justify-center h-screen">
        <div className="flex flex-col items-center gap-4 animate-fade-in">
          <div
            className="animate-spin"
            style={{
              width: 36,
              height: 36,
              border: "3px solid rgba(14,165,233,0.15)",
              borderTopColor: "var(--primary)",
              borderRadius: "50%",
            }}
          />
          <p className="text-sm text-muted">Loading DoctorAI...</p>
        </div>
      </div>
    );
  }

  if (!user) {
    return <AuthScreen onAuth={setUser} />;
  }

  return <DashboardView user={user} onLogout={handleLogout} />;
}
