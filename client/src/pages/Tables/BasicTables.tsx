import PageBreadcrumb from "../../components/common/PageBreadCrumb";
import ComponentCard from "../../components/common/ComponentCard";
import PageMeta from "../../components/common/PageMeta";
import AnalyzedDocuments from "../../components/tables/BasicTables/AnalyzedDocuments";

export default function BasicTables() {
  return (
    <>
      <PageMeta
        title="React.js Finance Dashboard"
        description="Table for finance dashboard"
      />
      <PageBreadcrumb pageTitle="Basic Tables" />
      <div className="space-y-6">
        <ComponentCard title="Basic Table 1">
          <AnalyzedDocuments />
        </ComponentCard>
      </div>
    </>
  );
}
