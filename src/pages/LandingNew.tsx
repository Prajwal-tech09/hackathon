import { useNavigate } from "react-router-dom";
import { SignedIn, SignedOut } from "@clerk/clerk-react";
import { Button } from "@/components/ui/button";
import { ArrowRight, Bot, Zap, Shield, GitBranch, CheckCircle2, Code2 } from "lucide-react";
import NavBar from "@/components/NavBar";

export default function LandingNew() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#0A1929] via-[#071318] to-[#0A1929]">
      {/* Navigation */}
      <NavBar />

      {/* Hero Section */}
      <section className="relative overflow-hidden pt-32 pb-20 sm:pt-40 sm:pb-32">
        {/* Ambient Glow Effects */}
        <div className="absolute top-20 left-1/4 w-96 h-96 bg-[#00D9FF]/10 rounded-full blur-3xl" />
        <div className="absolute bottom-20 right-1/4 w-96 h-96 bg-[#00D9FF]/10 rounded-full blur-3xl" />

        <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center">
            {/* Badge */}
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-[#00D9FF]/10 border border-[#00D9FF]/30 mb-8 animate-fade-in-up">
              <div className="w-2 h-2 rounded-full bg-[#00D9FF] animate-pulse" />
              <span className="text-sm font-medium text-white">Autonomous Multi-Agent System</span>
            </div>

            {/* Main Title */}
            <h1 className="text-5xl sm:text-7xl font-bold text-white mb-6 animate-fade-in-up leading-tight">
              Autonomous CI/CD
              <br />
              <span className="bg-gradient-to-r from-[#00D9FF] to-[#00A8CC] bg-clip-text text-transparent">
                Healing Agent
              </span>
            </h1>

            {/* Subtitle */}
            <p className="text-lg sm:text-xl text-[#8B9AA8] max-w-2xl mx-auto mb-10 animate-fade-in-up leading-relaxed">
              AI-powered agents that automatically detect, classify, and fix test failures in your repository.
              No manual intervention required.
            </p>

            {/* CTA Buttons */}
            <div className="flex flex-col sm:flex-row items-center justify-center gap-4 animate-fade-in-up">
              <SignedOut>
                <Button
                  size="lg"
                  onClick={() => navigate("/signup")}
                  className="bg-[#00D9FF] hover:bg-[#33E0FF] text-[#0A1929] font-semibold text-lg px-8 py-6 w-full sm:w-auto transition-all hover:-translate-y-1 shadow-lg shadow-[#00D9FF]/30"
                >
                  Get Started Free
                  <ArrowRight className="w-5 h-5 ml-2" />
                </Button>
                <Button
                  size="lg"
                  variant="outline"
                  onClick={() => navigate("/login")}
                  className="border-2 border-[#132F4C] text-white hover:border-[#00D9FF] hover:bg-[#00D9FF]/10 text-lg px-8 py-6 w-full sm:w-auto transition-all"
                >
                  Sign In
                </Button>
              </SignedOut>
              <SignedIn>
                <Button
                  size="lg"
                  onClick={() => navigate("/dashboard")}
                  className="bg-[#00D9FF] hover:bg-[#33E0FF] text-[#0A1929] font-semibold text-lg px-8 py-6 w-full sm:w-auto transition-all hover:-translate-y-1 shadow-lg shadow-[#00D9FF]/30"
                >
                  Go to Dashboard
                  <ArrowRight className="w-5 h-5 ml-2" />
                </Button>
              </SignedIn>
            </div>

            {/* Stats */}
            <div className="grid grid-cols-3 gap-6 max-w-3xl mx-auto mt-20 animate-fade-in-up">
              <div className="bg-[#132F4C]/50 backdrop-blur-sm border border-[#00D9FF]/20 rounded-xl p-6 hover:border-[#00D9FF]/50 transition-all hover:-translate-y-1">
                <div className="text-4xl font-bold text-[#00D9FF] mb-2">100%</div>
                <div className="text-sm text-[#8B9AA8]">Automated</div>
              </div>
              <div className="bg-[#132F4C]/50 backdrop-blur-sm border border-[#00D9FF]/20 rounded-xl p-6 hover:border-[#00D9FF]/50 transition-all hover:-translate-y-1">
                <div className="text-4xl font-bold text-[#00D9FF] mb-2">7</div>
                <div className="text-sm text-[#8B9AA8]">AI Agents</div>
              </div>
              <div className="bg-[#132F4C]/50 backdrop-blur-sm border border-[#00D9FF]/20 rounded-xl p-6 hover:border-[#00D9FF]/50 transition-all hover:-translate-y-1">
                <div className="text-4xl font-bold text-[#00D9FF] mb-2">&lt;5min</div>
                <div className="text-sm text-[#8B9AA8]">Avg Fix Time</div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* Features Section */}
      <section className="py-20 relative">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="text-center mb-16">
            <h2 className="text-4xl sm:text-5xl font-bold text-white mb-4">
              How It Works
            </h2>
            <p className="text-[#8B9AA8] max-w-2xl mx-auto text-lg">
              Multi-agent system handles the entire pipeline from detection to deployment
            </p>
          </div>

          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {[
              {
                icon: GitBranch,
                title: "Auto Clone & Detect",
                description: "Automatically clones your repo, detects project type, and installs dependencies",
              },
              {
                icon: Bot,
                title: "AI Classification",
                description: "Classifier agent identifies bug types: syntax, logic, imports, and more",
              },
              {
                icon: Code2,
                title: "LLM-Powered Fixes",
                description: "GPT-4 generates minimal, targeted code fixes for each detected issue",
              },
              {
                icon: CheckCircle2,
                title: "Auto Testing",
                description: "Executor agent re-runs tests after each fix to verify success",
              },
              {
                icon: Zap,
                title: "Smart Commits",
                description: "Commits fixes with [AI-AGENT] prefix to a new branch, never touches main",
              },
              {
                icon: Shield,
                title: "Safe & Isolated",
                description: "Runs in Docker containers with resource limits and security controls",
              },
            ].map((feature, index) => (
              <div
                key={index}
                className="bg-[#132F4C]/50 backdrop-blur-sm border border-[#00D9FF]/20 rounded-xl p-8 hover:border-[#00D9FF]/50 transition-all hover:-translate-y-1 group"
              >
                <div className="w-14 h-14 rounded-xl bg-[#00D9FF]/10 border border-[#00D9FF]/30 flex items-center justify-center mb-6 group-hover:bg-[#00D9FF]/20 transition-all">
                  <feature.icon className="w-7 h-7 text-[#00D9FF]" />
                </div>
                <h3 className="text-xl font-semibold text-white mb-3">{feature.title}</h3>
                <p className="text-[#8B9AA8] leading-relaxed">{feature.description}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="py-24 relative">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center relative">
          <h2 className="text-4xl sm:text-5xl font-bold text-white mb-6">
            Ready to Heal Your Pipeline?
          </h2>
          <p className="text-xl text-[#8B9AA8] mb-10 leading-relaxed">
            Join developers who trust AI agents to fix their CI/CD failures automatically
          </p>
          <SignedOut>
            <Button
              size="lg"
              onClick={() => navigate("/signup")}
              className="bg-[#00D9FF] hover:bg-[#33E0FF] text-[#0A1929] font-semibold text-lg px-10 py-6 transition-all hover:-translate-y-1 shadow-lg shadow-[#00D9FF]/40"
            >
              Get Started Free
              <ArrowRight className="w-5 h-5 ml-2" />
            </Button>
          </SignedOut>
          <SignedIn>
            <Button
              size="lg"
              onClick={() => navigate("/dashboard")}
              className="bg-[#00D9FF] hover:bg-[#33E0FF] text-[#0A1929] font-semibold text-lg px-10 py-6 transition-all hover:-translate-y-1 shadow-lg shadow-[#00D9FF]/40"
            >
              Go to Dashboard
              <ArrowRight className="w-5 h-5 ml-2" />
            </Button>
          </SignedIn>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t border-[#132F4C] py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex flex-col md:flex-row items-center justify-between gap-4">
            <div className="flex items-center gap-3">
              <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-[#00D9FF] to-[#00A8CC] flex items-center justify-center">
                <Bot className="w-5 h-5 text-white" />
              </div>
              <span className="font-semibold text-white">CI/CD Healer</span>
            </div>
            <p className="text-sm text-[#8B9AA8]">
              © 2026 CI/CD Healing Agent · Built with AI
            </p>
          </div>
        </div>
      </footer>
    </div>
  );
}
