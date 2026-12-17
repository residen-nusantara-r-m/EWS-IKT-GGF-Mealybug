import type { NextApiRequest, NextApiResponse } from "next";

export default async function handler(
  _request: NextApiRequest,
  response: NextApiResponse,
) {
  const url = process.env.NEXT_PUBLIC_SUPABASE_URL || process.env.SUPABASE_URL;
  const key =
    process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY ||
    process.env.SUPABASE_ANON_KEY;

  if (!url || !key) {
    response.status(200).json({
      status: "ok",
      service: "ews-ikt-ggf-mealybug",
      supabase: { configured: false, connected: false },
    });
    return;
  }

  try {
    const health = await fetch(`${url.replace(/\/$/, "")}/auth/v1/health`, {
      headers: { apikey: key, Authorization: `Bearer ${key}` },
      cache: "no-store",
    });
    response.status(200).json({
      status: "ok",
      service: "ews-ikt-ggf-mealybug",
      supabase: {
        configured: true,
        connected: health.ok,
        status: health.status,
      },
    });
  } catch {
    response.status(200).json({
      status: "ok",
      service: "ews-ikt-ggf-mealybug",
      supabase: { configured: true, connected: false },
    });
  }
}
