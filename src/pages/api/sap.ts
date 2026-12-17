import type { NextApiRequest, NextApiResponse } from "next";
import fs from "node:fs";
import path from "node:path";

type SapRow = {
  pg: string;
  lokasi: string;
  aktivitas: string;
  months: number[];
};

export default function handler(request: NextApiRequest, response: NextApiResponse) {
  const seedPath = path.join(process.cwd(), "storage", "seed", "sap_mitigasi.json");
  const rows: SapRow[] = JSON.parse(fs.readFileSync(seedPath, "utf8"));
  const pg = typeof request.query.pg === "string" ? request.query.pg : "ALL";
  const search = typeof request.query.search === "string" ? request.query.search : "";
  const activity = typeof request.query.activity === "string" ? request.query.activity : "ALL";

  let filtered = rows;
  if (pg !== "ALL") filtered = filtered.filter((row) => row.pg === pg);
  if (activity !== "ALL") filtered = filtered.filter((row) => row.aktivitas === activity);
  if (search) filtered = filtered.filter((row) => row.lokasi.toLowerCase().includes(search.toLowerCase()));

  const byLocation = new Map<string, SapRow[]>();
  filtered.forEach((row) => {
    const key = `${row.pg}-${row.lokasi}`;
    byLocation.set(key, [...(byLocation.get(key) || []), row]);
  });

  const matrix = [...byLocation.entries()].map(([key, items]) => {
    const first = items[0];
    const ant = items.find((item) => item.aktivitas === "Psg Umpan Semut");
    const spray = items.find((item) => item.aktivitas === "Spray Batang");
    const antMonths = ant?.months || Array(12).fill(0);
    const sprayMonths = spray?.months || Array(12).fill(0);
    const antPct = antMonths.reduce((sum, value) => sum + value, 0) / 12 * 100;
    const sprayPct = sprayMonths.reduce((sum, value) => sum + value, 0) / 12 * 100;
    const pct = (antPct + sprayPct) / 2;
    return {
      key,
      pg: first.pg,
      lokasi: first.lokasi,
      status: "PSFC",
      umur: 8,
      effective: 8.5,
      netto: 10,
      activity: ant && spray ? "Umpan + Spray" : ant ? "Psg Umpan Semut" : "Spray Batang",
      antMonths,
      sprayMonths,
      pct: Number(pct.toFixed(1)),
    };
  });

  const antRows = filtered.filter((row) => row.aktivitas === "Psg Umpan Semut");
  const sprayRows = filtered.filter((row) => row.aktivitas === "Spray Batang");
  const average = (items: SapRow[]) => items.length
    ? items.reduce((sum, row) => sum + row.months.reduce((monthSum, value) => monthSum + value, 0) / 12 * 100, 0) / items.length
    : 0;

  response.status(200).json({
    kpis: {
      locations: byLocation.size,
      ant: Number(average(antRows).toFixed(1)),
      spray: Number(average(sprayRows).toFixed(1)),
      routine: matrix.filter((item) => item.pct >= 75).length,
      low: matrix.filter((item) => item.pct < 50).length,
    },
    monthly: Array.from({ length: 12 }, (_, monthIndex) => ({
      month: monthIndex + 1,
      ant: antRows.length ? antRows.reduce((sum, row) => sum + row.months[monthIndex], 0) / antRows.length * 100 : 0,
      spray: sprayRows.length ? sprayRows.reduce((sum, row) => sum + row.months[monthIndex], 0) / sprayRows.length * 100 : 0,
    })),
    matrix,
  });
}
