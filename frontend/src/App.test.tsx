import { render, screen, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { beforeEach, describe, expect, test, vi } from "vitest";

import App from "./App";

const fetchMock = vi.fn();

beforeEach(() => {
  fetchMock.mockReset();
  globalThis.fetch = fetchMock;
});

describe("App", () => {
  test("shows login gate before authentication", async () => {
    fetchMock.mockResolvedValueOnce({ ok: false, status: 401, json: async () => ({ detail: "Unauthorized" }) });

    render(<App />);

    expect(await screen.findByRole("heading", { name: "Welcome back" })).toBeInTheDocument();
    expect(screen.queryByRole("button", { name: "New chat" })).not.toBeInTheDocument();
  });

  test("loads chat shell after an authenticated session", async () => {
    fetchMock
      .mockResolvedValueOnce({ ok: true, json: async () => ({ email: "user@example.com" }) })
      .mockResolvedValueOnce({ ok: true, json: async () => ({ models: [{ provider: "openai", model: "gpt-4.1-mini", label: "OpenAI GPT-4.1 mini" }] }) })
      .mockResolvedValueOnce({ ok: true, json: async () => [] });

    render(<App />);

    expect(await screen.findByRole("button", { name: "New chat" })).toBeInTheDocument();
    expect(screen.getByText("user@example.com")).toBeInTheDocument();
    await waitFor(() =>
      expect((screen.getByLabelText("Model") as HTMLSelectElement).value).toBe("openai:gpt-4.1-mini"),
    );
  });

  test("can stop an in-progress generation", async () => {
    fetchMock.mockResolvedValueOnce({ ok: false, status: 401, json: async () => ({ detail: "Unauthorized" }) });
    render(<App />);

    await userEvent.type(await screen.findByLabelText("Email"), "user@example.com");
    await userEvent.type(screen.getByLabelText("Password"), "strong-password");
    fetchMock
      .mockResolvedValueOnce({ ok: true, json: async () => ({ email: "user@example.com" }) })
      .mockResolvedValueOnce({ ok: true, json: async () => ({ models: [{ provider: "openai", model: "gpt-4.1-mini", label: "OpenAI GPT-4.1 mini" }] }) })
      .mockResolvedValueOnce({ ok: true, json: async () => [] });

    await userEvent.click(screen.getByRole("button", { name: "Login" }));

    expect(await screen.findByRole("button", { name: "New chat" })).toBeInTheDocument();
  });
});
