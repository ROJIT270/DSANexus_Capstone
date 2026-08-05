import { SearchInputField } from "./components/search-field";
import { Settings, Share } from "lucide-react";

interface NavBarProps {
  searchQuery?: string;
  onSearchChange?: (query: string) => void;
  healthStatus?: string;
  showSearch?: boolean;
  showActions?: boolean;
}

export const NavBar = ({
  searchQuery = "",
  onSearchChange,
  healthStatus = "healthy",
  showSearch = true,
  showActions = false,
}: NavBarProps) => {
  return (
    <div className="flex justify-between items-center p-3 bg-white border-b border-gray-200">
      <div className="flex gap-12 items-center">
        <h3 className="text-2xl font-bold text-gray-900">Insight Engine</h3>
        {showSearch && (
          <SearchInputField 
            value={searchQuery}
            inputOnChange={(e) => onSearchChange && onSearchChange(e.target.value)}
          />
        )}
      </div>
      <div className="flex gap-6 items-center">
        {/* System Health Badge */}
        <div className="flex items-center gap-2 px-3 py-1 rounded-full text-xs font-semibold bg-gray-50 border border-gray-200">
          <span className={`w-2.5 h-2.5 rounded-full ${healthStatus === "healthy" ? "bg-emerald-500 animate-pulse" : "bg-red-500"}`}></span>
          <span className="text-gray-700">{healthStatus === "healthy" ? "Engine Connected" : "Engine Offline"}</span>
        </div>
        {showActions && (
          <>
            <Settings className="cursor-pointer text-gray-600 hover:text-black transition" />
            <Share className="cursor-pointer text-gray-600 hover:text-black transition" />
          </>
        )}
        <div className="h-6 w-[1px] bg-gray-300"></div>
        <div className="flex gap-2 items-center">
          <div>
            <h3 className="font-bold text-sm text-gray-900">Sushrin</h3>
            <p className="text-xs text-gray-500">Research Lead</p>
          </div>
          <img
            width="36"
            className="rounded-full"
            src="https://pfpmaker.com/images/tools/ai-avatars-3.webp"
            alt="Avatar"
          />
        </div>
      </div>
    </div>
  );
};

