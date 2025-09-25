import PageMeta from "../../components/common/PageMeta";
import FileUpload from "../../components/common/FileUpload";

export default function Home() {
  return (
    <>
      <PageMeta
        title="React.js Finance Dashboard"
        description="This is React.js Finance Statement Dashboard page using React.js Tailwind CSS"
      />
      <div className="grid grid-cols-12 gap-4 md:gap-6">
        <div className="col-span-12 space-y-6 xl:col-span-7">
          <FileUpload />
        </div>
      </div>
    </>
  );
}
