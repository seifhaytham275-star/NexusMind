# Verified Orbita repository source

- Repository: https://github.com/seifhaytham275-star/Orbita
- Ref: main
- Source path: src/app/api/settings/ai-key/route.ts
- Retrieved by NexusMind allowlisted sync. This is repository content, not live customer data.

## Source content

import { NextResponse } from "next/server";
import { createSupabaseServerClient } from "@/lib/supabase/server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

export async function GET() {
  const supabase = await createSupabaseServerClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return NextResponse.json({ error: "سجّل الدخول أولًا." }, { status: 401 });
  return NextResponse.json({
    configured: Boolean(process.env.OPENROUTER_API_KEY?.trim()),
    provider: "orbita-platform",
    mode: "platform-managed"
  });
}

// API keys are managed centrally by Orbita. Customer-supplied keys are no longer accepted.
export async function POST() {
  return NextResponse.json({ error: "مفاتيح الذكاء الاصطناعي تُدار مركزيًا بواسطة Orbita. لا تحتاج لإضافة مفتاح شخصي." }, { status: 410 });
}

export async function DELETE() {
  return NextResponse.json({ error: "لا توجد مفاتيح شخصية لإدارتها من حساب العميل." }, { status: 410 });
}
