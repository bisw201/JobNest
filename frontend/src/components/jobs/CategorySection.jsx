
import {
  Code,
  Palette,
  Megaphone,
  BarChart3,
  BriefcaseBusiness,
  Headphones,
} from "lucide-react";

const categories = [
  { name: "Technology", jobs: "120+ jobs", icon: Code },
  { name: "Design", jobs: "80+ jobs", icon: Palette },
  { name: "Marketing", jobs: "95+ jobs", icon: Megaphone },
  { name: "Finance", jobs: "65+ jobs", icon: BarChart3 },
  { name: "Business", jobs: "75+ jobs", icon: BriefcaseBusiness },
  { name: "Customer Support", jobs: "50+ jobs", icon: Headphones },
];

function CategorySection() {
  return (
    <section className="mx-auto max-w-7xl px-6 py-20">
      <div className="mb-10 flex flex-wrap items-end justify-between gap-4">
        <div>
          <p className="text-sm font-semibold uppercase tracking-wider text-blue-600">
            Explore opportunities
          </p>
          <h2 className="mt-2 text-3xl font-bold text-gray-900">
            Popular Categories
          </h2>
          <p className="mt-2 text-gray-500">
            Explore jobs across different industries.
          </p>
        </div>
      </div>

      <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
        {categories.map((category) => {
          const Icon = category.icon;

          return (
            <div
              key={category.name}
              className="group rounded-2xl border border-gray-200 bg-white p-6 transition hover:-translate-y-1 hover:border-blue-200 hover:shadow-lg"
            >
              <div className="flex items-center gap-4">
                <div className="rounded-xl bg-blue-50 p-3 text-blue-600 transition group-hover:bg-blue-600 group-hover:text-white">
                  <Icon size={25} />
                </div>

                <div>
                  <h3 className="font-semibold text-gray-900">
                    {category.name}
                  </h3>
                  <p className="mt-1 text-sm text-gray-500">
                    {category.jobs}
                  </p>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </section>
  );
}

export default CategorySection;
