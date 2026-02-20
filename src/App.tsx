import { Toaster } from "@/components/ui/toaster";
import { Toaster as Sonner } from "@/components/ui/sonner";
import { TooltipProvider } from "@/components/ui/tooltip";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { BrowserRouter, Routes, Route, Navigate } from "react-router-dom";
import { ClerkProvider } from "@clerk/clerk-react";
import { AgentProvider } from "@/context/AgentContext";
import { ThemeProvider } from "@/context/ThemeContext";
import LandingNew from "./pages/LandingNew";
import LoginNew from "./pages/LoginNew";
import SignUpNew from "./pages/SignUpNew";
import DashboardNew from "./pages/DashboardNew";
import NotFound from "./pages/NotFound";

const queryClient = new QueryClient();

// Get Clerk publishable key from environment
const CLERK_PUBLISHABLE_KEY = import.meta.env.VITE_CLERK_PUBLISHABLE_KEY;

if (!CLERK_PUBLISHABLE_KEY) {
  console.warn('Missing VITE_CLERK_PUBLISHABLE_KEY in environment variables');
}

const App = () => (
  <ClerkProvider 
    publishableKey={CLERK_PUBLISHABLE_KEY}
    appearance={{
      baseTheme: undefined,
      variables: {
        colorPrimary: '#00D9FF',
        colorBackground: '#0A1929',
        colorInputBackground: '#132F4C',
        colorInputText: '#FFFFFF',
      },
    }}
  >
    <QueryClientProvider client={queryClient}>
      <ThemeProvider>
        <TooltipProvider>
          <AgentProvider>
            <Toaster />
            <Sonner />
            <BrowserRouter>
              <Routes>
                <Route path="/" element={<LandingNew />} />
                <Route path="/login" element={<LoginNew />} />
                <Route path="/signup" element={<SignUpNew />} />
                <Route path="/dashboard" element={<DashboardNew />} />
                
                {/* Redirect old routes to new ones */}
                <Route path="/sign-in/*" element={<Navigate to="/login" replace />} />
                <Route path="/sign-up/*" element={<Navigate to="/signup" replace />} />
                
                {/* Catch-all route */}
                <Route path="*" element={<NotFound />} />
              </Routes>
            </BrowserRouter>
          </AgentProvider>
        </TooltipProvider>
      </ThemeProvider>
    </QueryClientProvider>
  </ClerkProvider>
);

export default App;
