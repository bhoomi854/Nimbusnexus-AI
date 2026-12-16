import api from "./api";
export const download = (p, kind, parameter) =>
  api.getUri({
    url: "/api/reports/download",
    params: { ...p, kind, parameter },
  });
