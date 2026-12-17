import type { NextApiRequest, NextApiResponse } from "next";
import fs from "node:fs";
import path from "node:path";

export default function handler(request: NextApiRequest, response: NextApiResponse) {
  const seedPath = path.join(process.cwd(), "storage", "seed", "qc_workbook.json");
  const seed = JSON.parse(fs.readFileSync(seedPath, "utf8"));
  let rows = seed.records || [];
  const pg = typeof request.query.pg === "string" ? request.query.pg : "ALL";
  const age = typeof request.query.age === "string" ? request.query.age : "ALL";
  const search = typeof request.query.search === "string" ? request.query.search : "";
  if (pg !== "ALL") rows = rows.filter((row: any) => row.pg === pg);
  if (age !== "ALL") rows = rows.filter((row: any) => row.age === age);
  if (search) rows = rows.filter((row: any) => `${row.block} ${row.observer}`.toLowerCase().includes(search.toLowerCase()));

  const pageSize = 30;
  const page = Math.max(0, Number(request.query.page || 0));
  const paged = rows.slice(page * pageSize, (page + 1) * pageSize);
  response.status(200).json({
    total: rows.length,
    page,
    pageSize,
    rows: paged.map((row: any) => ({
      date: row.date,
      age: row.age,
      pg: row.pg,
      region: row.region,
      block: row.block,
      clone: row.clone,
      observer: row.observer,
      samples: row.samples,
      mb: row.mb,
      rate: row.rate,
    })),
  });
}
