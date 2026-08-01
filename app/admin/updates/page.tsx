"use client";

import { useRouter } from "next/navigation";
import { PageTitle, RECENT_UPDATES } from "../shared";

export default function UpdatesPage() {
  const router = useRouter();
  return (
    <div className="max-w-3xl mx-auto">
      <div className="mb-6 flex items-center justify-between">
        <PageTitle title="최근 업데이트" desc="관리자 홈에 표시되는 업데이트 전체 목록입니다." />
        <button
          onClick={() => router.push("/admin")}
          className="text-sm font-semibold text-gray-500 hover:text-brand shrink-0"
        >
          &lt; 관리자 홈으로
        </button>
      </div>
      <ol className="space-y-4 border-l border-gray-200 pl-4">
        {RECENT_UPDATES.map((update) => (
          <li key={update.text} className="relative">
            <span className="absolute -left-[21px] top-1.5 h-2.5 w-2.5 rounded-full border-2 border-white bg-brand" />
            <p className="text-xs text-gray-400">{update.date}</p>
            <p className="text-sm text-gray-700">{update.text}</p>
          </li>
        ))}
      </ol>
    </div>
  );
}
