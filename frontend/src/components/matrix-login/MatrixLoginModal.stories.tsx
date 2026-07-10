import type { Meta, StoryObj } from "@storybook/react";
import { MatrixLoginModal } from "./MatrixLoginModal";
import { AuthProvider } from "@/context/AuthContext";

const meta: Meta<typeof MatrixLoginModal> = {
  title: "MatrixLogin/MatrixLoginModal",
  component: MatrixLoginModal,
  decorators: [
    (Story) => (
      <AuthProvider>
        <Story />
      </AuthProvider>
    ),
  ],
  tags: ["autodocs"],
};

export default meta;
type Story = StoryObj<typeof MatrixLoginModal>;

export const Open: Story = { args: { isOpen: true, onClose: () => {} } };
export const Closed: Story = { args: { isOpen: false, onClose: () => {} } };
