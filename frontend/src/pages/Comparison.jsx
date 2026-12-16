import useAnalytics from "../hooks/useAnalytics";
import Table from "../components/Table";
import Comparison from "../charts/ComparisonChart";
export default function Compare({ p, enabled, cities, dark, metric }) {
  let q = useAnalytics("comparison", p, enabled);
  return (
    <>
      <Comparison {...{ q, cities, dark, metric }} />
      <Table {...{ q, cities }} />
    </>
  );
}
