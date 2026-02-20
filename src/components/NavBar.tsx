import { Bot } from "lucide-react";
import { useNavigate } from "react-router-dom";
import { SignedIn, SignedOut, UserButton } from "@clerk/clerk-react";
import { Button } from "@/components/ui/button";

export default function NavBar() {
  const navigate = useNavigate();

  return (
    <nav className="fixed top-0 left-0 right-0 z-50 border-b border-[#132F4C] bg-[#0A1929]/80 backdrop-blur-md">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16">
          {/* Logo */}
          <button
            onClick={() => navigate("/")}
            className="flex items-center gap-3 hover:opacity-80 transition-opacity"
          >
            <div className="w-10 h-10 rounded-lg bg-gradient-to-br from-[#00D9FF] to-[#00A8CC] flex items-center justify-center shadow-lg shadow-[#00D9FF]/20">
              <Bot className="w-6 h-6 text-white" />
            </div>
            <span className="font-bold text-xl text-white">CI/CD Healer</span>
          </button>

          {/* Auth Buttons */}
          <div className="flex items-center gap-3">
            <SignedOut>
              <Button
                variant="ghost"
                onClick={() => navigate("/login")}
                className="text-white hover:text-[#00D9FF] hover:bg-[#00D9FF]/10 transition-all"
              >
                Sign In
              </Button>
              <Button
                onClick={() => navigate("/signup")}
                className="bg-[#00D9FF] hover:bg-[#33E0FF] text-[#0A1929] font-semibold transition-all hover:-translate-y-0.5 shadow-lg shadow-[#00D9FF]/30"
              >
                Sign Up
              </Button>
            </SignedOut>
            <SignedIn>
              <Button
                variant="ghost"
                onClick={() => navigate("/dashboard")}
                className="text-white hover:text-[#00D9FF] hover:bg-[#00D9FF]/10 transition-all"
              >
                Dashboard
              </Button>
              <UserButton
                appearance={{
                  elements: {
                    avatarBox: "w-9 h-9 border-2 border-[#00D9FF]",
                    userButtonPopoverCard: "bg-[#0A1929] border border-[#00D9FF]/30",
                    userButtonPopoverActionButton: "text-white hover:bg-[#00D9FF]/10",
                    userButtonPopoverActionButtonText: "text-white",
                    userButtonPopoverActionButtonIcon: "text-[#00D9FF]",
                    userButtonPopoverFooter: "hidden",
                    userPreviewMainIdentifier: "text-white",
                    userPreviewSecondaryIdentifier: "text-[#8B9AA8]",
                  },
                }}
              />
            </SignedIn>
          </div>
        </div>
      </div>
    </nav>
  );
}
