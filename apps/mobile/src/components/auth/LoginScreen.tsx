"use client";

import React, { useState } from "react";
import { View, Text, TextInput, TouchableOpacity, ActivityIndicator } from "react-native";
import { useAuth } from "@/hooks/useAuth";
import { styles } from "@/components/common/styles";

/**
 * Login screen for EvidenceEU mobile app
 * @platform web mobile
 */
export function LoginScreen() {
  const { login, isLoading, error } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const handleLogin = async () => {
    if (!email || !password) return;

    const success = await login(email, password);
    if (!success) {
      // Error is already displayed via hook
    }
  };

  return (
    <View style={styles.container}>
      <Text style={styles.title}>EvidenceEU</Text>
      <Text style={styles.subtitle}>Cross-border document intelligence</Text>

      <View style={styles.formContainer}>
        <Text style={styles.label}>Email</Text>
        <TextInput
          style={styles.input}
          value={email}
          onChangeText={setEmail}
          placeholder="Enter your email"
          keyboardType="email-address"
          autoCapitalize="none"
        />

        <Text style={styles.label}>Password</Text>
        <TextInput
          style={styles.input}
          value={password}
          onChangeText={setPassword}
          placeholder="Enter your password"
          secureTextEntry
        />

        {error && <Text style={styles.error}>{error}</Text>}

        <TouchableOpacity
          style={[styles.button, isLoading && styles.buttonDisabled]}
          onPress={handleLogin}
          disabled={isLoading}
        >
          {isLoading ? (
            <ActivityIndicator color="#fff" />
          ) : (
            <Text style={styles.buttonText}>Sign In</Text>
          )}
        </TouchableOpacity>
      </View>

      <View style={styles.footer}>
        <Text style={styles.footerText}>Secure. Cross-border. Intelligent.</Text>
      </View>
    </View>
  );
}
/**
 * @platform web mobile
 * Mobile-optimized login screen using Expo Router for navigation.
 * @mobile-gap: No browser authentication redirects - uses expo-auth-session for native OAuth.
 */