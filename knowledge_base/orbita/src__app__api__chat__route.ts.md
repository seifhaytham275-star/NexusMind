# Verified Orbita repository source

- Repository: https://github.com/seifhaytham275-star/Orbita
- Ref: main
- Source path: src/app/api/chat/route.ts
- Retrieved by NexusMind allowlisted sync. This is repository content, not live customer data.

## Source content

import { NextResponse } from "next/server";
import { createSupabaseServerClient } from "@/lib/supabase/server";

export const runtime = "nodejs";
export const dynamic = "force-dynamic";

type ChatMessage = { role: "user" | "assistant"; content: string };
type Organization = {
  id: string;
  planCode: string;
};

const fail = (message: string, status = 400) => NextResponse.json({ error: message }, { status });

async function getBusinessContext(supabase: Awaited<ReturnType<typeof createSupabaseServerClient>>, userId: string): Promise<Organization | null> {
  const { data, error } = await supabase.from("memberships")
    .select("organization_id,organizations(plan_code,subscription_status,features_enabled,trial_ends_at,subscription_ends_at)")
    .eq("user_id", userId).order("created_at", { ascending: true }).limit(1).maybeSingle();
  if (error || !data) return null;
  const org = Array.isArray(data.organizations) ? data.organizations[0] : data.organizations;
  const accessEndsAt = org?.subscription_ends_at ?? org?.trial_ends_at;
  const accessEndsAtMs = accessEndsAt ? Date.parse(accessEndsAt) : Number.NaN;
  if (!org || org.plan_code !== "business" || !org.features_enabled ||
      !["active", "trial"].includes(org.subscription_status) ||
      !Number.isFinite(accessEndsAtMs) || accessEndsAtMs <= Date.now()) return null;
  return { id: data.organization_id, planCode: org.plan_code };
}

function validMessages(value: unknown): ChatMessage[] | null {
  if (!Array.isArray(value) || value.length < 1 || value.length > 24) return null;
  const messages: ChatMessage[] = [];
  let total = 0;
  for (const item of value) {
    if (!item || typeof item !== "object" || Array.isArray(item)) return null;
    const role = (item as { role?: unknown }).role;
    const content = (item as { content?: unknown }).content;
    if ((role !== "user" && role !== "assistant") || typeof content !== "string") return null;
    const normalized = content.trim();
    if (!normalized || normalized.length > 5000) return null;
    total += normalized.length;
    if (total > 18000) return null;
    messages.push({ role, content: normalized });
  }
  if (messages[messages.length - 1]?.role !== "user") return null;
  return messages;
}

async function callOpenRouter(messages: ChatMessage[]) {
  const apiKey = process.env.OPENROUTER_API_KEY?.trim();
  if (!apiKey) throw new Error("خدمة Orbita Chat غير مهيأة على الخادم حاليًا.");
  const model = process.env.OPENROUTER_BUSINESS_MODEL?.trim() || "anthropic/claude-sonnet-4";
  const response = await fetch("https://openrouter.ai/api/v1/chat/completions", {
    method: "POST",
    headers: {
      Authorization: "Bearer " + apiKey,
      "Content-Type": "application/json",
      "HTTP-Referer": process.env.NEXT_PUBLIC_SITE_URL || "https://orbita-tau-seven.vercel.app",
      "X-Title": "Orbita Chat"
    },
    body: JSON.stringify({
      model,
      messages: [
        {
          role: "system",
          content: "You are Orbita Chat, a general-purpose conversational AI assistant. Help with explanations, learning, brainstorming, writing, planning, and everyday questions. Respond in the language used by the user; when the user writes Arabic, use clear Egyptian Arabic unless they request otherwise. Maintain conversational context from the supplied messages. Be accurate, state uncertainty, and never claim to have accessed company databases, websites, files, or external services unless the user has supplied the information in this conversation. Do not claim to have performed real-world actions. Keep responses clear and useful."
        },
        ...messages
      ],
      temperature: 0.55,
      max_tokens: 1000
    }),
    signal: AbortSignal.timeout(25000),
    cache: "no-store"
  });
  if (!response.ok) {
    const errorBody = await response.text().catch(() => "");
    let providerMessage = "";
    try {
      const parsed = JSON.parse(errorBody) as { error?: { message?: string } };
      providerMessage = parsed.error?.message || "";
    } catch { /* provider may return non-JSON error text */ }
    console.error("[Orbita Chat] OpenRouter request failed", {
      status: response.status,
      model,
      message: providerMessage.slice(0, 300)
    });
    throw new Error(providerMessage
      ? "OpenRouter رفض الطلب: " + providerMessage.slice(0, 240)
      : "تعذر على Orbita Chat إكمال الطلب من مزود الذكاء الاصطناعي (" + response.status + "). حاول مرة أخرى لاحقًا.");
  }
  const payload = await response.json() as {
    choices?: Array<{ message?: { content?: string | Array<{ text?: string }> } }>;
    model?: string;
  };
  const content = payload.choices?.[0]?.message?.content;
  const reply = (typeof content === "string" ? content : Array.isArray(content) ? content.map(part => part.text || "").join("\n") : "").trim();
  if (!reply) throw new Error("وصل رد فارغ من مزود الذكاء الاصطناعي. حاول مرة أخرى.");
  return { reply: reply.slice(0, 10000), model: payload.model || model };
}

export async function GET() {
  const supabase = await createSupabaseServerClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return fail("سجّل الدخول أولًا.", 401);
  const org = await getBusinessContext(supabase, user.id);
  if (!org) return fail("Orbita Chat متاح حاليًا في باقة Business فقط.", 403);
  const { data: latest, error } = await supabase.from("agent_tasks")
    .select("input,result,created_at").eq("organization_id", org.id)
    .eq("requested_by", user.id).eq("agent_name", "Insight")
    .contains("input", { channel: "orbita-chat" })
    .order("created_at", { ascending: false }).limit(1).maybeSingle();
  if (error) return fail("تعذر تحميل محادثتك السابقة.", 503);
  const input = latest?.input as { messages?: unknown } | null;
  const messages = Array.isArray(input?.messages) ? input.messages : [];
  const result = latest?.result as { reply?: unknown } | null;
  return NextResponse.json({
    messages,
    lastReply: typeof result?.reply === "string" ? result.reply : null,
    configured: Boolean(process.env.OPENROUTER_API_KEY?.trim())
  });
}

export async function POST(request: Request) {
  const supabase = await createSupabaseServerClient();
  const { data: { user } } = await supabase.auth.getUser();
  if (!user) return fail("سجّل الدخول أولًا.", 401);
  const org = await getBusinessContext(supabase, user.id);
  if (!org) return fail("Orbita Chat متاح حاليًا في باقة Business فقط.", 403);

  const body: unknown = await request.json().catch(() => null);
  const messages = body && typeof body === "object" && !Array.isArray(body)
    ? validMessages((body as { messages?: unknown }).messages) : null;
  if (!messages) return fail("المحادثة غير صالحة أو طويلة جدًا. ابدأ رسالة جديدة أو قلّل طول المحادثة.");
  if (!process.env.OPENROUTER_API_KEY?.trim()) return fail("خدمة Orbita Chat غير مهيأة على الخادم حاليًا.", 503);

  const windowStart = new Date(Date.now() - 60_000).toISOString();
  const { count: recent, error: rateError } = await supabase.from("agent_tasks")
    .select("id", { count: "exact", head: true }).eq("organization_id", org.id)
    .eq("requested_by", user.id).eq("agent_name", "Insight")
    .contains("input", { channel: "orbita-chat" }).gte("created_at", windowStart);
  if (rateError) return fail("تعذر التحقق من معدل الطلبات. حاول مرة أخرى.", 503);
  if ((recent ?? 0) >= 20) return fail("وصلت للحد المؤقت: 20 رسالة في الدقيقة. انتظر قليلًا ثم حاول.", 429);

  const monthStart = new Date();
  monthStart.setDate(1);
  monthStart.setHours(0, 0, 0, 0);
  const [{ count: monthlyTasks, error: usageError }, { data: plan, error: planError }] = await Promise.all([
    supabase.from("agent_tasks").select("id", { count: "exact", head: true })
      .eq("organization_id", org.id).gte("created_at", monthStart.toISOString()),
    supabase.from("subscription_plans").select("limits").eq("code", org.planCode).maybeSingle()
  ]);
  if (usageError || planError || !plan) return fail("تعذر التحقق من حد الاستخدام الشهري. حاول مرة أخرى.", 503);
  const limits = plan.limits as { max_agent_tasks_month?: number } | null;
  const monthlyLimit = Number(limits?.max_agent_tasks_month ?? 0);
  if (monthlyLimit > 0 && (monthlyTasks ?? 0) >= monthlyLimit) {
    return fail("وصلت إلى الحد الشهري لاستخدام الذكاء الاصطناعي في باقة Business.", 429);
  }

  try {
    const generated = await callOpenRouter(messages);
    const lastUserMessage = messages[messages.length - 1].content;
    const { error: saveError } = await supabase.from("agent_tasks").insert({
      organization_id: org.id,
      requested_by: user.id,
      // Insight is an existing allowed task type; the channel tag keeps Orbita Chat
      // separate from Astro's specialist-agent task feed without a DB schema change.
      agent_name: "Insight",
      title: lastUserMessage.slice(0, 180),
      input: { channel: "orbita-chat", messages },
      result: { reply: generated.reply, model: generated.model, provider: "openrouter" },
      status: "completed"
    });
    if (saveError) {
      console.error("[Orbita Chat] Response generated but history save failed", { code: saveError.code });
      return NextResponse.json({
        reply: generated.reply,
        model: generated.model,
        historySaved: false,
        warning: "تم إنشاء الرد، لكن تعذر حفظه في سجل المحادثة."
      });
    }
    await supabase.from("audit_logs").insert({
      organization_id: org.id,
      actor_id: user.id,
      action: "orbita.chat_message",
      target_type: "agent_task",
      metadata: { provider: "openrouter", model: generated.model }
    });
    return NextResponse.json({ reply: generated.reply, model: generated.model, historySaved: true });
  } catch (error) {
    const message = error instanceof Error ? error.message : "حدث خطأ أثناء إرسال الرسالة.";
    return fail(message, 502);
  }
}
