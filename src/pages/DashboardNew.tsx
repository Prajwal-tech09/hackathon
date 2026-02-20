import { useAgent } from "@/context/AgentContext";
import { useNavigate } from "react-router-dom";
import { SignedIn, SignedOut, useUser, useClerk } from "@clerk/clerk-react";
import InputSection from "@/components/InputSection";
import RunSummaryCard from "@/components/RunSummaryCard";
import ScorePanel from "@/components/ScorePanel";
import FixesTable from "@/components/FixesTable";
import CICDTimeline from "@/components/CICDTimeline";
import { Button } from "@/components/ui/button";
import { RefreshCw, Download, LogOut, Bot } from "lucide-react";
import { toast } from "sonner";
import NavBar from "@/components/NavBar";

export default function DashboardNew() {
  const { result, resetResult, isLoading } = useAgent();
  const navigate = useNavigate();
  const { user } = useUser();
  const { signOut } = useClerk();

  const handleDownload = () => {
    if (!result) return;
    const blob = new Blob([JSON.stringify(result, null, 2)], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "results.json";
    a.click();
    URL.revokeObjectURL(url);
    toast.success("Results downloaded!");
  };

  const handleLogout = async () => {
    await signOut();
    navigate("/");
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#0A1929] via-[#071318] to-[#0A1929]">
      {/* Navigation */}
      <NavBar />

      {/* Ambient Glow Effects */}
      <div className="absolute top-20 left-1/4 w-96 h-96 bg-[#00D9FF]/10 rounded-full blur-3xl" />
      <div className="absolute bottom-20 right-1/4 w-96 h-96 bg-[#00D9FF]/10 rounded-full blur-3xl" />

      <main className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-24">
        {/* Protected Content - Only for signed-in users */}
        <SignedIn>
          {/* Welcome Section */}
          <div className="text-center mb-12 animate-fade-in-up">
            <div className="inline-flex items-center gap-2 px-4 py-2 rounded-full bg-[#00D9FF]/10 border border-[#00D9FF]/30 mb-6">
              <div className="w-2 h-2 rounded-full bg-[#00D9FF] animate-pulse" />
              <span className="text-sm font-medium text-white">Autonomous Multi-Agent Pipeline</span>
            </div>
            <h1 className="text-4xl sm:text-5xl font-bold text-white mb-4">
              Welcome, {user?.firstName || "Developer"}!
            </h1>
            <p className="text-base text-[#8B9AA8] max-w-2xl mx-auto leading-relaxed mb-2">
              {user?.emailAddresses[0]?.emailAddress}
            </p>
            <p className="text-base text-[#8B9AA8] max-w-2xl mx-auto leading-relaxed">
              Run the healing agent on your repository to automatically detect and fix CI/CD failures
            </p>
          </div>

          {/* User Actions */}
          <div className="flex justify-center mb-10">
            <Button
              onClick={handleLogout}
              variant="outline"
              className="border-2 border-[#132F4C] text-white hover:border-[#00D9FF] hover:bg-[#00D9FF]/10 transition-all"
            >
              <LogOut className="w-4 h-4 mr-2" />
              Logout
            </Button>
          </div>

          {/* Input Section */}
          <div className="mb-10 stagger-children">
            <div className="bg-[#132F4C]/50 backdrop-blur-sm border border-[#00D9FF]/20 rounded-2xl p-8 shadow-2xl">
              <div className="[&_label]:!text-white [&_input]:!text-white [&_input]:!bg-[#0A1929] [&_input]:!border-[#132F4C] [&_input::placeholder]:!text-[#8B9AA8] [&_h2]:!text-white [&_p]:!text-[#8B9AA8] [&_span]:!text-white [&_.text-muted-foreground]:!text-[#8B9AA8] [&_.text-primary]:!text-[#00D9FF]">
                <InputSection />
              </div>
            </div>
          </div>

          {/* Results */}
          {result && !isLoading && (
            <div className="space-y-8 stagger-children">
              {/* Results header */}
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <div className="w-2 h-2 rounded-full bg-[#00D9FF] animate-pulse" />
                  <span className="text-sm text-white">Pipeline Complete</span>
                </div>
                <div className="flex items-center gap-3">
                  <button
                    onClick={handleDownload}
                    className="flex items-center gap-2 px-4 py-2 rounded-lg bg-[#132F4C]/50 border border-[#00D9FF]/20 text-sm text-white hover:border-[#00D9FF]/50 transition-all hover:-translate-y-0.5"
                  >
                    <Download className="w-4 h-4" />
                    results.json
                  </button>
                  <button
                    onClick={resetResult}
                    className="flex items-center gap-2 px-4 py-2 rounded-lg bg-[#132F4C]/50 border border-[#00D9FF]/20 text-sm text-[#8B9AA8] hover:text-white hover:border-[#00D9FF]/50 transition-all hover:-translate-y-0.5"
                  >
                    <RefreshCw className="w-4 h-4" />
                    Reset
                  </button>
                </div>
              </div>

              {/* Summary + Score row */}
              <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
                <RunSummaryCard result={result} />
                <ScorePanel score={result.score} iterationsUsed={result.iterations_used} />
              </div>

              {/* Fixes table */}
              <FixesTable fixes={result.fixes} />

              {/* Timeline */}
              <CICDTimeline
                timeline={result.timeline}
                totalIterations={5}
              />

              {/* Raw JSON */}
              <details className="bg-[#132F4C]/50 backdrop-blur-sm border border-[#00D9FF]/20 rounded-2xl p-6">
                <summary className="cursor-pointer text-sm text-[#8B9AA8] hover:text-white transition-colors select-none">
                  📄 View raw results.json
                </summary>
                <div className="mt-4">
                  <pre className="text-xs text-[#00D9FF]/80 bg-[#0A1929] rounded-lg p-4 overflow-x-auto border border-[#00D9FF]/30">
                    {JSON.stringify(result, null, 2)}
                  </pre>
                </div>
              </details>
            </div>
          )}

          {/* Empty state for signed-in users */}
          {!result && !isLoading && (
            <div className="text-center py-20">
              <div className="w-20 h-20 rounded-2xl bg-[#00D9FF]/10 border-2 border-[#00D9FF]/30 flex items-center justify-center mx-auto mb-6">
                <Bot className="w-10 h-10 text-[#00D9FF]" />
              </div>
              <p className="text-base text-[#8B9AA8]">
                Enter a GitHub repo URL above and click "Run Agent" to see results
              </p>
            </div>
          )}
        </SignedIn>

        {/* Sign-in prompt for non-authenticated users */}
        <SignedOut>
          <div className="text-center py-20">
            <div className="w-20 h-20 rounded-2xl bg-[#00D9FF]/10 border-2 border-[#00D9FF]/30 flex items-center justify-center mx-auto mb-6">
              <span className="text-4xl">🔒</span>
            </div>
            <h2 className="text-2xl font-bold text-white mb-4">Authentication Required</h2>
            <p className="text-base text-[#8B9AA8] mb-8 max-w-md mx-auto">
              Please sign in to access the CI/CD Healing Dashboard and run the agent.
            </p>
            <Button
              size="lg"
              onClick={() => navigate("/login")}
              className="bg-[#00D9FF] hover:bg-[#33E0FF] text-[#0A1929] font-semibold transition-all hover:-translate-y-1 shadow-lg shadow-[#00D9FF]/30"
            >
              Sign In to Continue
            </Button>
          </div>
        </SignedOut>
      </main>

      {/* Footer */}
      <footer className="border-t border-[#132F4C] mt-20 py-8">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 text-center">
          <p className="text-sm text-[#8B9AA8]">
            CI/CD Healing Agent · Autonomous Repair Pipeline · Built with AI
          </p>
        </div>
      </footer>
    </div>
  );
}
