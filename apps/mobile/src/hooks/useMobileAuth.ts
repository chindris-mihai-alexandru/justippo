"use client";

import { useState, useCallback } from "react";
import { useRouter } from "expo-router";
import * as AuthSession from "expo-auth-session";
import { Platform } from "react-native";
import { useSharedAuth } from "@evidenceeu/shared/auth";

/**
 * Mobile authentication hook with platform-specific OAuth flows
 * @platform web mobile:adapter
 * @mobile-gap: window.location redirects on web → expo-auth-session on mobile
 */
export function useMobileAuth() {
  const [isAuthenticating, setIsAuthenticating] = useState(false);
  const [authError, setAuthError] = useState<string | null>(null);
  const router = useRouter();
  const sharedAuth = useSharedAuth();

  const authenticate = useCallback(async (provider: string, authCode?: string) => {
    if (Platform.OS === "web") {
      // Web uses window.location redirect (existing implementation)
      return await sharedAuth.authenticate(provider, authCode);
    }

    // Mobile uses expo-auth-session
    setIsAuthenticating(true);
    setAuthError(null);

    try {
      // Start OAuth flow with native redirect handling
      const redirectUri = AuthSession.makeRedirectUri({
        path: "auth/callback",
        scheme: "evidenceeu",
      });

      const authResponse = await AuthSession.startAsync({
        authUrl: `${process.env.EXPO_AUTH_URL}/oauth/authorize?provider=${provider}`,
        returnUrl: redirectUri,
      });

      if (authResponse.type === "success" && authResponse.params?.code) {
        // Exchange code for token using your backend
        const tokenResponse = await fetch(`/api/auth/${provider}/token`, {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            code: authResponse.params.code,
            redirect_uri: redirectUri,
          }),
        });

        if (tokenResponse.ok) {
          const { token, user } = await tokenResponse.json();
          await sharedAuth.setAuthToken(token);
          await sharedAuth.setUser(user);

          // Navigate to appropriate screen
          router.replace("/(tabs)");
          return true;
        } else {
          throw new Error("Failed to authenticate");
        }
      } else if (authResponse.type === "cancel") {
        throw new Error("Authentication cancelled by user");
      } else {
        throw new Error("Authentication failed");
      }
    } catch (error) {
      const errorMessage = error instanceof Error ? error.message : "Authentication error";
      setAuthError(errorMessage);
      return false;
    } finally {
      setIsAuthenticating(false);
    }
  }, [sharedAuth, router]);

  const logout = useCallback(async () => {
    await sharedAuth.clearAuth();
    router.replace("/login");
  }, [sharedAuth, router]);

  const getStoredToken = useCallback(() => {
    return sharedAuth.getAuthToken();
  }, [sharedAuth]);

  return {
    isAuthenticating,
    authError,
    authenticate,
    logout,
    getStoredToken,
  };
}