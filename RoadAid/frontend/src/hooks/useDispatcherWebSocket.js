
import { useEffect, useRef, useState } from "react";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

function getWebSocketUrl() {
  if (!API_BASE_URL) {
    throw new Error("VITE_API_BASE_URL is not configured.");
  }

  const apiUrl = new URL(API_BASE_URL);
  const protocol = apiUrl.protocol === "https:" ? "wss:" : "ws:";

  return `${protocol}//${apiUrl.host}/ws/dispatcher`;
}

export function useDispatcherWebSocket(onEvent) {
  const [connectionStatus, setConnectionStatus] = useState("CONNECTING");

  const callbackRef = useRef(onEvent);

  useEffect(() => {
    callbackRef.current = onEvent;
  }, [onEvent]);

  useEffect(() => {
    let socket;
    let reconnectTimer;
    let reconnectDelay = 1000;
    let isActive = true;

    function connect() {
      if (!isActive) return;

      try {
        socket = new WebSocket(getWebSocketUrl());
      } catch (error) {
        console.error("WebSocket initialization failed:", error);
        setConnectionStatus("DISCONNECTED");
        scheduleReconnect();
        return;
      }

      socket.onopen = () => {
        reconnectDelay = 1000;
        setConnectionStatus("CONNECTED");
      };

      socket.onmessage = (message) => {
        try {
          const event = JSON.parse(message.data);
          callbackRef.current?.(event);
        } catch (error) {
          console.error("Invalid WebSocket event:", error);
        }
      };

      socket.onclose = () => {
        setConnectionStatus("DISCONNECTED");
        scheduleReconnect();
      };

      socket.onerror = () => {
        socket.close();
      };
    }

    function scheduleReconnect() {
      if (!isActive || reconnectTimer) return;

      reconnectTimer = setTimeout(() => {
        reconnectTimer = null;
        connect();
      }, reconnectDelay);

      reconnectDelay = Math.min(reconnectDelay * 2, 30000);
    }

    connect();

    return () => {
      isActive = false;
      clearTimeout(reconnectTimer);

      if (socket) {
        socket.onclose = null;
        socket.close();
      }
    };
  }, []);

  return connectionStatus;
}
