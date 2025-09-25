import { createContext, useContext, useState, ReactNode } from "react";
import { useEffect } from "react";
import api from "../backendApi";
type User = {
  username: string;
};

type AuthContextType = {
  user: User | null;
  login: (username: string) => Promise<void>;
  logout: () => void;
};

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export function AuthProvider({ children }: { children: ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [token, setToken] = useState(localStorage.getItem("jwt_token"));
  
  useEffect(() => {
    const fetchUser = async () => {
      if (token) {
        try {
          if (user?.username) {
            const userRes = await api.get(user.username);
            setUser(userRes.data);
          } else {
            if (localStorage.getItem("username")) {
              const username = localStorage.getItem("username");
              if (username) {
                setUser({ username });
              } else {
                logout();
              }
            }else{
              logout();
            }
          }
        } catch (err) {
          console.error("Failed to fetch user data", err);
          logout(); 
        }
      }
    };
    fetchUser();
  }, [token]);

  const login = async (username: string) => {
    setUser({ username });
  };

  const logout = () => setUser(null);

  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider");
  }
  return context;
}