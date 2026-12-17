import type { NextApiRequest, NextApiResponse } from "next";
import fs from "node:fs";
import path from "node:path";

export default function handler(request: NextApiRequest, response: NextApiResponse) {
  const seedPath = path.join(process.cwd(), "storage", "seed", "qc_workbook.json");
  const seed = JSON.parse(fs.readFileSync(seedPath, "utf8"));
  let rows = seed.records || [];
  const pg = typeof request.query.pg === "string" ? request.query.pg : "ALL";
  const age = typeof request.query.age === "string" ? request.query.age : "ALL";
  const direction = typeof request.query.direction === "string" ? request.query.direction : "ALL";
  const search = typeof request.query.search === "string" ? request.query.search : "";
  if (pg !== "ALL") rows = rows.filter((row: any) => row.pg === pg);
  if (age !== "ALL") rows = rows.filter((row: any) => row.age === age);
  if (search) rows = rows.filter((row: any) => `${row.block} ${row.region}`.toLowerCase().includes(search.toLowerCase()));

  const map = new Map<string, any[]>();
  rows.forEach((row: any) => {
    const key = `${row.pg}-${row.block}`;
    map.set(key, [...(map.get(key) || []), row]);
  });
  let locations = [...map.entries()].map(([key, items]) => {
    const sorted = items.slice().sort((a, b) => String(a.date).localeCompare(String(b.date)));
    const latest = sorted[sorted.length - 1];
    const peak = sorted.reduce((best, item) => Number(item.rate || 0) > Number(best.rate || 0) ? item : best, sorted[0]);
    const first = Number(sorted[0]?.rate || 0);
    const last = Number(latest?.rate || 0);
    const delta = last - first;
    const trendDirection = delta > 0.01 ? "Naik" : delta < -0.01 ? "Turun" : "Stabil";
    const trendCode = delta > 0.01 ? "up" : delta < -0.01 ? "down" : "flat";
    const proj2 = Math.max(0, Math.min(1, last + delta * 0.5));
    const proj4 = Math.max(0, Math.min(1, last + delta));
    return {
      key,
      pg: latest.pg,
      block: latest.block,
      region: latest.region,
      count: sorted.length,
      latestDate: latest.date,
      latestAge: latest.age,
      latestRate: last,
      peakRate: Number(peak.rate || 0),
      peakStatus: peak.rate >= 0.05 ? "Critical" : peak.rate >= 0.025 ? "Mayor" : "Minor",
      trendDirection,
      trendCode,
      proj2,
      proj4,
      proj4Status: proj4 >= 0.05 ? "Critical" : proj4 >= 0.025 ? "Mayor" : "Minor",
    };
  });
  if (direction !== "ALL") locations = locations.filter((item) => item.trendCode === direction);

  locations.sort((a, b) => b.peakRate - a.peakRate);
  response.status(200).json({ total: locations.length, locations });
}
