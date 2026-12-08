import type {Options} from '@docusaurus/plugin-content-docs';

type SidebarItemsGeneratorOption = NonNullable<Options['sidebarItemsGenerator']>;

type GeneratedItems = Awaited<
  ReturnType<SidebarItemsGeneratorOption>
>;
type GeneratedItem = GeneratedItems[number];

// Các thư mục gốc được gộp: category chỉ chứa đúng 1 bài sẽ hiện thành link thẳng.
const FLATTENED_DIRS: ReadonlySet<string> = new Set(['react-native']);

function flattenItem(item: GeneratedItem): GeneratedItem {
  if (item.type !== 'category') {
    return item;
  }
  const children = item.items.map(flattenItem);
  const [onlyChild] = children;
  const isSingleDoc =
    children.length === 1 && onlyChild.type === 'doc' && !item.link;
  if (isSingleDoc) {
    // Giữ nhãn của category để tên mục trên sidebar không đổi.
    return {...onlyChild, label: item.label};
  }
  return {...item, items: children};
}

/**
 * Category chỉ có 1 bài thì không cần dropdown — thay bằng link thẳng tới bài đó.
 * URL của bài giữ nguyên vì file không bị di chuyển.
 */
const flattenSingleDocCategories: SidebarItemsGeneratorOption = async ({
  defaultSidebarItemsGenerator,
  ...args
}) => {
  const items = await defaultSidebarItemsGenerator(args);
  const rootDir = args.item.dirName.split('/')[0];
  return FLATTENED_DIRS.has(rootDir) ? items.map(flattenItem) : items;
};

export default flattenSingleDocCategories;
