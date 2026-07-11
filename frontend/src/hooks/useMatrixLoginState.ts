"use client";

import { useState, useCallback } from "react";

type LoginStatus = "idle" | "loading" | "error" | "success";

interface UseMatrixLoginStateOptions {
  readonly onSuccess: () => void;
}

interface MatrixLoginState {
  readonly status: LoginStatus;
  readonly error: string | null;
  readonly email: string;
  readonly password: string;
  readonly setEmail: (value: string) => void;
  readonly setPassword: (value: string) => void;
  readonly submit: () => void;
}

export function useMatrixLoginState({
  onSuccess,
}: Readonly<UseMatrixLoginStateOptions>): MatrixLoginState {
  const [status, setStatus] = useState<LoginStatus>("idle");
  const [error, setError] = useState<string | null>(null);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");

  const submit = useCallback(() => {
    setStatus("loading");
    setError(null);

    // Mock authentication — simulates a 1s delay then succeeds
    setTimeout(() => {
      setStatus("success");
      onSuccess();
    }, 1000);
  }, [onSuccess]);

  return { status, error, email, password, setEmail, setPassword, submit };
}
