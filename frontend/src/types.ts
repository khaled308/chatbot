export type Role = "user" | "assistant" | "system" | "tool";

export interface Message {
  id: number;
  conversation_id: number;
  role: Role;
  content: string;
  created_at: string;
  pending?: boolean;
  failed?: string;
}

export interface Conversation {
  id: number;
  user_id: number;
  title: string;
  created_at: string;
  updated_at: string;
  preview?: string | null;
}

export interface Tag {
  id: number;
  name: string;
}

export interface Me {
  id: number;
  name: string;
  email: string;
  role: string;
}
