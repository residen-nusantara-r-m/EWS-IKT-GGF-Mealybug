import type { NextApiRequest, NextApiResponse } from "next";
import fs from "node:fs";
import path from "node:path";

type SeedRecord = {
  age?: string;
  date?: string;
  month?: string;
  year?: number;
  region?: string;
  pg?: string;
  block?: string;
  observer?: string;
  samples?: number;
  hands?: number;
  mbTotal?: number;
  mb?: number;
  rate?: number;
};

function classify(rate: number) {
  if (rate >= 0.05) return "Critical";
  if (rate >= 0.025) return "Mayor";
  return "Minor";
}

export default function handler(request: NextApiRequest, response: NextApiResponse) {
  const seedPath = path.join(process.cwd(), "storage", "seed", "qc_workbook.json");
  if (!fs.existsSync(seedPath)) {
    response.status(404).json({ error: "Seed data tidak ditemukan" });
    return;
  }

  const seed = JSON.parse(fs.readFileSync(seedPath, "utf8"));
  let records: SeedRecord[] = seed.records || [];

  const pg = typeof request.query.pg === "string" ? request.query.pg : "ALL";
  const region = typeof request.query.region === "string" ? request.query.region : "ALL";
  const age = typeof request.query.age === "string" ? request.query.age : "10 MG";
  const month = typeof request.query.month === "string" ? request.query.month : "ALL";
  const status = typeof request.query.status === "string" ? request.query.status : "ALL";
  const search = typeof request.query.search === "string" ? request.query.search.trim() : "";

  if (pg !== "ALL") records = records.filter((item) => item.pg === pg);
  if (region !== "ALL") records = records.filter((item) => item.region === region);
  if (age !== "ALL") records = records.filter((item) => item.age === age);
  if (month !== "ALL") records = records.filter((item) => item.month === month);
  if (status !== "ALL") records = records.filter((item) => classify(Number(item.rate || 0)) === status);
  if (search) {
    const needle = search.toLowerCase();
    records = records.filter((item) =>
      String(item.block || "").toLowerCase().includes(needle) ||
      String(item.observer || "").toLowerCase().includes(needle)
    );
  }

  const locations = new Set(records.map((item) => `${item.pg}-${item.block}`));
  const avgRate = records.length
    ? records.reduce((sum, item) => sum + Number(item.rate || 0), 0) / records.length
    : 0;
  const statusCounts = {
    Minor: records.filter((item) => classify(Number(item.rate || 0)) === "Minor").length,
    Mayor: records.filter((item) => classify(Number(item.rate || 0)) === "Mayor").length,
    Critical: records.filter((item) => classify(Number(item.rate || 0)) === "Critical").length,
  };
  const criticalLocations = new Set(
    records.filter((item) => classify(Number(item.rate || 0)) === "Critical").map((item) => `${item.pg}-${item.block}`)
  );

  const locationMap = new Map<string, SeedRecord[]>();
  records.forEach((item) => {
    const key = String(item.block || "");
    locationMap.set(key, [...(locationMap.get(key) || []), item]);
  });
  const topLocations = [...locationMap.entries()]
    .map(([block, items]) => ({
      block,
      pg: items[0]?.pg || "",
      region: items[0]?.region || "",
      rate: items.reduce((sum, item) => sum + Number(item.rate || 0), 0) / items.length,
      observations: items.length,
    }))
    .sort((a, b) => b.rate - a.rate)
    .slice(0, 10);

  const monthMap = new Map<string, SeedRecord[]>();
  records.forEach((item) => {
    const key = String(item.month || "Tanpa Bulan");
    monthMap.set(key, [...(monthMap.get(key) || []), item]);
  });
  const trend = [...monthMap.entries()]
    .sort((a, b) => a[0].localeCompare(b[0]))
    .map(([monthName, items]) => ({
      month: monthName,
      rate: items.reduce((sum, item) => sum + Number(item.rate || 0), 0) / items.length,
    }))
    .slice(-12);

  const regions = [...new Set((seed.records || []).map((item: SeedRecord) => item.region).filter(Boolean))]
    .sort();
  const months = [...new Set((seed.records || []).map((item: SeedRecord) => item.month).filter(Boolean))]
    .sort();

  response.status(200).json({
    kpis: {
      totalLocations: locations.size,
      avgRatePct: Number((avgRate * 100).toFixed(2)),
      criticalLocations: criticalLocations.size,
      totalObservations: records.length,
      totalSamples: records.reduce((sum, item) => sum + Number(item.samples || 0), 0),
    },
    statusCounts,
    topLocations,
    trend,
    regions,
    months,
  });
}
