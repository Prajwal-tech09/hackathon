import { SignUp } from "@clerk/clerk-react";
import { Bot } from "lucide-react";
import { useNavigate } from "react-router-dom";

export default function SignUpNew() {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-gradient-to-br from-[#0A1929] via-[#071318] to-[#0A1929] flex items-center justify-center p-4">
      {/* Ambient Glow Effects */}
      <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-[#00D9FF]/10 rounded-full blur-3xl" />
      <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-[#00D9FF]/10 rounded-full blur-3xl" />

      {/* Sign Up Card */}
      <div className="relative w-full max-w-md">
        {/* Logo */}
        <button
          onClick={() => navigate("/")}
          className="flex items-center justify-center gap-3 mb-8 mx-auto hover:opacity-80 transition-opacity"
        >
          <div className="w-12 h-12 rounded-xl bg-gradient-to-br from-[#00D9FF] to-[#00A8CC] flex items-center justify-center shadow-lg shadow-[#00D9FF]/30">
            <Bot className="w-7 h-7 text-white" />
          </div>
          <span className="font-bold text-2xl text-white">CI/CD Healer</span>
        </button>

        {/* Welcome Text */}
        <div className="text-center mb-8">
          <h1 className="text-3xl font-bold text-white mb-2">Create Account</h1>
          <p className="text-[#8B9AA8]">Get started with your free account</p>
        </div>

        {/* Clerk Sign Up Component */}
        <div className="bg-[#132F4C]/50 backdrop-blur-sm border border-[#00D9FF]/20 rounded-2xl p-8 shadow-2xl">
          <SignUp
            appearance={{
              elements: {
                rootBox: "w-full",
                card: "bg-transparent shadow-none",
                headerTitle: "hidden",
                headerSubtitle: "hidden",
                socialButtonsBlockButton: "bg-[#0A1929] border-[#00D9FF]/30 text-white hover:bg-[#00D9FF]/10 hover:border-[#00D9FF]",
                formButtonPrimary: "bg-[#00D9FF] hover:bg-[#33E0FF] text-[#0A1929] font-semibold shadow-lg shadow-[#00D9FF]/30",
                formFieldInput: "bg-[#0A1929] border-[#132F4C] text-white placeholder:text-[#8B9AA8]",
                footerActionLink: "text-[#00D9FF] hover:text-[#33E0FF]",
                identityPreviewText: "text-white",
                formFieldLabel: "text-white",
                dividerLine: "bg-[#132F4C]",
                dividerText: "text-[#8B9AA8]",
              },
            }}
            routing="path"
            path="/signup"
            signInUrl="/login"
            redirectUrl="/dashboard"
          />
        </div>

        {/* Back to Home Link */}
        <div className="text-center mt-6">
          <button
            onClick={() => navigate("/")}
            className="text-[#8B9AA8] hover:text-[#00D9FF] transition-colors text-sm"
          >
            ← Back to Home
          </button>
        </div>
      </div>
    </div>
  );
}
