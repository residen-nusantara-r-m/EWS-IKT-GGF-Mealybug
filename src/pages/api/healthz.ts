import type { NextApiRequest, NextApiResponse } from "next";
import healthHandler from "./health";

export default function handler(
  request: NextApiRequest,
  response: NextApiResponse,
) {
  return healthHandler(request, response);
}
