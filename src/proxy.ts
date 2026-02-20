import { clerkMiddleware, createRouteMatcher } from '@clerk/nextjs/server';

// Define public routes that don't require authentication
const isPublicRoute = createRouteMatcher([
  '/',
  '/sign-in(.*)',
  '/sign-up(.*)',
  '/api/webhook(.*)',
  '/health',
]);

// Define protected API routes
const isProtectedApiRoute = createRouteMatcher([
  '/api/run-agent(.*)',
  '/api/runs(.*)',
  '/ws(.*)',
]);

export default clerkMiddleware((auth, request) => {
  // Allow public routes without authentication
  if (isPublicRoute(request)) {
    return;
  }

  // Protect API routes
  if (isProtectedApiRoute(request)) {
    auth().protect();
  }

  // Protect all other routes by default
  auth().protect();
});

export const config = {
  matcher: [
    // Skip Next.js internals and static files
    '/((?!_next|[^?]*\\.(?:html?|css|js(?!on)|jpe?g|webp|png|gif|svg|ttf|woff2?|ico|csv|docx?|xlsx?|zip|webmanifest)).*)',
    // Always run for API routes
    '/(api|trpc)(.*)',
  ],
};
