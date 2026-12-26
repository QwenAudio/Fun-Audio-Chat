import { useState, useEffect, useCallback, useRef } from "react";
import { WSMessage } from "../../../protocol/types";
import { decodeMessage, encodeMessage } from "../../../protocol/encoder";

export const useSocket = ({
  onMessage,
  uri,
  onDisconnect: onDisconnectProp,
}: {
  onMessage?: (message: WSMessage) => void;
  uri: string;
  onDisconnect?: () => void;
}) => {
  const lastMessageTime = useRef<null|number>(null);
  const [isConnected, setIsConnected] = useState(false);
  const [socket, setSocket] = useState<WebSocket | null>(null);
  const activeSocket = useRef<WebSocket | null>(null);

  const sendMessage = useCallback(
    (message: WSMessage) => {
      if (!socket || !isConnected || socket.readyState !== WebSocket.OPEN) {
        console.log("socket not connected");
        return;
      }
      socket.send(encodeMessage(message));
    },
    [isConnected, socket],
  );

  const onConnect = useCallback(() => {
    console.log("connected, now waiting for handshake.");
    // setIsConnected(true);
  }, [setIsConnected]);

  const disconnect = useCallback((ws: WebSocket | null) => {
    // A previous socket can finish closing after a new one has started.
    if (!ws || ws !== activeSocket.current) {
      return;
    }
    activeSocket.current = null;
    lastMessageTime.current = null;
    if (ws.readyState !== WebSocket.CLOSED) {
      ws.close();
    }
    setSocket(null);
    setIsConnected(false);
    onDisconnectProp?.();
  }, [onDisconnectProp]);

  const onMessageEvent = useCallback(
    (eventData: MessageEvent) => {
      if (eventData.currentTarget !== activeSocket.current) {
        return;
      }
      lastMessageTime.current = Date.now();
      const dataArray = new Uint8Array(eventData.data);
      const message = decodeMessage(dataArray);
      if (message.type == "handshake") {
        console.log("Handshake received, let's rocknroll.");
        setIsConnected(true);
      }
      if (!onMessage) {
        return;
      }
      onMessage(message);
    },
    [onMessage, setIsConnected],
  );

  const start = useCallback(() => {
    const ws = new WebSocket(uri);
    const previous = activeSocket.current;
    activeSocket.current = ws;
    previous?.close();
    setIsConnected(false);
    ws.binaryType = "arraybuffer";
    ws.addEventListener("open", onConnect);
    ws.addEventListener("close", () => disconnect(ws));
    ws.addEventListener("message", onMessageEvent);
    setSocket(ws);
    console.log("Socket created", ws);
    lastMessageTime.current = Date.now();
  }, [uri, onConnect, disconnect, onMessageEvent]);

  const stop = useCallback(() => {
    disconnect(activeSocket.current);
  }, [disconnect]);

  useEffect(() => {
    if(!isConnected){
      return;
    }
    let intervalId = setInterval(() => {
      if (lastMessageTime.current && Date.now() - lastMessageTime.current > 30000) {
        console.log("closing socket due to inactivity", socket);
        disconnect(socket);
        clearInterval(intervalId);
      }
    }, 500);

    return () => {
      clearInterval(intervalId);
    };
  }, [isConnected, socket, disconnect]);

  return {
    isConnected,
    socket,
    sendMessage,
    start,
    stop,
  };
};
